import json
import logging
import re
import subprocess
from typing import (
    Any,
    Dict,
    Mapping,
)

from solana import system_program
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.types import RPCResponse
from solana.transaction import Transaction
from solana.utils.helpers import decode_byte_string
from spl.token import (
    constants as spl_constance,
    instructions as spl_instructions,
)

from config import cfg
from src.account_schema_fields import (
    AccountSchemaField,
    TabulationField,
)

from . import utils

logger = logging.getLogger(__name__)


class SolanaClientMixin:
    def __init__(self):
        self.client = Client(cfg.validator)


class Wallet(SolanaClientMixin):
    def __init__(self, public_key: PublicKey = None, keypair: Keypair = None):
        super().__init__()
        self.public_key = public_key or keypair.public_key
        self.keypair = keypair

    @utils.wait_transaction_finalized
    def __air_drop(self, sol_amount: int):
        """
        Air drop sol for wallet
        """
        return self.client.request_airdrop(self.public_key, sol_amount)

    def air_drop_sol(self, amount: int):
        return self.__air_drop(int(1000000000 * amount))

    def air_drop_lamports(self, amount: int):
        return self.__air_drop(amount)

    @utils.wait_transaction_finalized
    def spl_create(self, payer: Keypair, mint: PublicKey):
        """
        Create spl wallet
        """
        client = Client(cfg.validator)

        tnx = (
            Transaction(fee_payer=payer.public_key)
            .add(
                system_program.create_account(
                    system_program.CreateAccountParams(
                        from_pubkey=payer.public_key,
                        new_account_pubkey=self.public_key,
                        lamports=client.get_minimum_balance_for_rent_exemption(
                            spl_constance.ACCOUNT_LEN
                        )["result"],
                        space=spl_constance.ACCOUNT_LEN,
                        program_id=spl_constance.TOKEN_PROGRAM_ID,
                    )
                )
            )
            .add(
                # create spl account
                spl_instructions.initialize_account(
                    spl_instructions.InitializeAccountParams(
                        program_id=spl_constance.TOKEN_PROGRAM_ID,
                        account=self.public_key,
                        mint=mint,
                        owner=payer.public_key,
                    )
                )
            )
        )

        return client.send_transaction(tnx, payer, self.keypair)


class SplMint(SolanaClientMixin):
    def __init__(self, mint: Keypair = None):
        super().__init__()
        self.mint = mint or Keypair.generate()

    @utils.wait_transaction_finalized
    def create(self, payer: Keypair, mint_authority: PublicKey):
        client = Client(cfg.validator)

        logger.info(f"Spl token create token: {self.mint.public_key}")

        tnx = (
            Transaction(fee_payer=payer.public_key)
            .add(
                system_program.create_account(
                    system_program.CreateAccountParams(
                        from_pubkey=payer.public_key,
                        new_account_pubkey=self.mint.public_key,
                        lamports=client.get_minimum_balance_for_rent_exemption(
                            spl_constance.MINT_LEN
                        )["result"],
                        space=spl_constance.MINT_LEN,
                        program_id=spl_constance.TOKEN_PROGRAM_ID,
                    )
                )
            )
            .add(
                spl_instructions.initialize_mint(
                    spl_instructions.InitializeMintParams(
                        program_id=spl_constance.TOKEN_PROGRAM_ID,
                        mint=self.mint.public_key,
                        decimals=9,
                        mint_authority=mint_authority,
                        freeze_authority=None,
                    )
                )
            )
        )

        return client.send_transaction(tnx, payer, self.mint)

    def mint_tokens(
        self,
        payer: Keypair,
        dest: PublicKey,
        mint_authority: PublicKey,
        amount: int,
    ):
        tnx = Transaction(fee_payer=payer.public_key).add(
            spl_instructions.mint_to(
                spl_instructions.MintToParams(
                    dest=dest,
                    mint=self.mint.public_key,
                    amount=amount,
                    program_id=spl_constance.TOKEN_PROGRAM_ID,
                    mint_authority=mint_authority,
                )
            )
        )

        return self.client.send_transaction(tnx, payer)


class Account(SolanaClientMixin):
    def __init__(self, public_key: PublicKey = None, keypair: Keypair = None):
        super().__init__()
        self.public_key = public_key or keypair.public_key
        self.keypair = keypair

    @utils.wait_transaction_finalized
    def create_native(
        self,
        payer: Keypair,
        space: int,
        balance: int = None,
        program_id: PublicKey = None,
    ):
        """
        Create native account (Rent exempt default if balance not specified)
        """
        lamports = (
            balance
            or self.client.get_minimum_balance_for_rent_exemption(space)["result"]
        )

        tnx = Transaction(fee_payer=payer.public_key).add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=self.public_key,
                    lamports=lamports,
                    space=space,
                    program_id=system_program.SYS_PROGRAM_ID,
                )
            )
        )

        if program_id:
            tnx = tnx.add(
                system_program.assign(
                    system_program.AssignParams(
                        program_id=program_id, account_pubkey=self.public_key
                    )
                )
            )

        return self.client.send_transaction(tnx, payer, self.keypair)

    def get_info(self, schema):
        """
        Get account info from solana and parse by current schema
        """
        logger.info(f"Get Account info for key: {self.public_key}")

        client = Client(cfg.validator)
        resp = client.get_account_info(self.public_key)

        data = self.__parse_account_data(resp, schema)

        logger.info(
            f"Parsed account data:\n {json.dumps(data, sort_keys=True, indent=4, default=str)}"
        )

        return data

    def __parse_account_data(
        self, resp: RPCResponse, schema: Mapping[str, AccountSchemaField]
    ):
        b58decoded = decode_byte_string(resp["result"]["value"]["data"][0])
        cursor = 0
        account_data: Dict[str, Any] = dict()
        for name, field in schema.items():
            if not isinstance(field, TabulationField):
                value = field.parse(
                    data=b58decoded[cursor : cursor + field.bytes_length],
                    parsed_values=account_data,
                )
                account_data[name] = value

            cursor += field.bytes_length

        logger.info(f"Account data len declared={cursor}, actual={len(b58decoded)}")

        return account_data


class PythAccount(SolanaClientMixin):
    PRICE_SPACE = 3312
    PRODUCT_SPACE = 512

    def __init__(
        self,
        price_seed: str,
        product_seed: str,
        ref_price: PublicKey,
        ref_product: PublicKey,
        oracle_kp: Keypair,
        main_test_wallet: Keypair,
        main_test_wallet_path: str,
    ):
        super().__init__()
        self.price_seed = price_seed
        self.product_seed = product_seed
        self.ref_price = ref_price
        self.ref_product = ref_product
        self.oracle_kp = oracle_kp
        self.main_test_wallet = main_test_wallet
        self.main_test_wallet_path = main_test_wallet_path

    def config(self) -> dict:
        price_addr = self.get_or_create(seed=self.price_seed, space=self.PRICE_SPACE)
        product_addr = self.get_or_create(
            seed=self.product_seed, space=self.PRODUCT_SPACE
        )

        self.init(
            price_addr=price_addr,
            product_addr=product_addr,
            ref_price=self.ref_price,
            ref_product=self.ref_product,
        )

        # self.start_price_updater(price_addr=price_addr)

        return {"price_addr": price_addr, "product_addr": product_addr}

    @utils.retry_fn(max_retries=2)
    def get_or_create(
        self,
        seed: str,
        space: int = None,
    ) -> PublicKey:
        logger.info(f"Create new pyth {seed} account...")

        pk = PublicKey.create_with_seed(
            self.main_test_wallet.public_key, seed, program_id=self.oracle_kp.public_key
        )
        acc_info = self.client.get_account_info(pk)

        if acc_info["result"]["value"] is not None:
            logger.info(f"pyth {seed} account already exist")
            return pk

        with subprocess.Popen(
            [
                cfg.pyth_mock_path,
                "-o",
                f"{self.oracle_kp.public_key}",
                "-u",
                cfg.validator,
                "-a",
                self.main_test_wallet_path,
                "create-account",
                "--seed",
                f"{seed}",
                "--space",
                f"{space}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            stdout, stderr = process.communicate()
            if stderr:
                raise Exception(f"Pyth account not created\n {stderr}")

            pk = PublicKey(stdout.decode().strip())

            logger.info(f"pyth {seed} account success created: Key: {pk}")

            return pk

    @utils.retry_fn(max_retries=2)
    def init(
        self,
        price_addr: PublicKey,
        product_addr: PublicKey,
        ref_price: PublicKey,
        ref_product: PublicKey,
    ):
        with subprocess.Popen(
            [
                cfg.pyth_mock_path,
                f"-o",
                f"{self.oracle_kp.public_key}",
                f"-a",
                f"{self.main_test_wallet_path}",
                f"-u",
                f"{cfg.validator}",
                f"init-accounts",
                f"--price",
                f"{price_addr}",
                f"--reference-price",
                f"{ref_price}",
                f"--product",
                f"{product_addr}",
                f"--reference-product",
                f"{ref_product}",
                f"--reference-url",
                f"{cfg.main_net_url}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            _, stderr = process.communicate()

            if stderr and "init with price" not in stderr.decode():
                raise Exception(f"Pyth account not initialized \n {stderr}")

            logger.info("Pyth account success initialized")

    @utils.retry_fn(max_retries=2)
    def start_price_updater(self, price_addr: PublicKey):
        with subprocess.Popen(
            [
                cfg.pyth_mock_path,
                f"-o",
                f"{self.oracle_kp.public_key}",
                f"-a",
                f"{self.main_test_wallet_path}",
                f"-u",
                f"{cfg.validator}",
                f"start-price-updater",
                f"-p",
                f"{price_addr}",
                f"-t",
                "3",
            ],
            shell=True,
            stdout=None,
            stderr=None,
            close_fds=True,
        ) as process:
            pass


class Solend(SolanaClientMixin):
    def __init__(self, program_id: PublicKey):
        super().__init__()
        self.program_id = program_id

    @utils.retry_fn(max_retries=2)
    def setup_lending_market(
        self,
        main_test_wallet: Keypair,
        main_test_wallet_path: str,
        oracle_addr: Keypair,
    ) -> PublicKey:
        with subprocess.Popen(
            [
                cfg.solend_mock_path,
                f"--url",
                f"{cfg.validator}",
                f"--program",
                f"{self.program_id}",
                f"create-market",
                f"--market-owner",
                f"{main_test_wallet.public_key}",
                f"--oracle",
                f"{oracle_addr.public_key}",
                "--switchboard-oracle",
                "nu11111111111111111111111111111111111111111",
                "--fee-payer",
                main_test_wallet_path,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            stdout, stderr = process.communicate()
            if stderr:
                raise Exception(f"Creating solend lending market failed \n {stderr}")

            if not stdout:
                raise Exception(f"Stdout is empty")

            parsed_pk = re.search(
                r"Creating lending market ([A-z0-9]{44})", stdout.decode().strip()
            ).group(1)

            return PublicKey(parsed_pk)

    @utils.retry_fn(max_retries=2)
    def setup_reserve(
        self,
        lending_market: PublicKey,
        source: Keypair,
        pyth_price: PublicKey,
        pyth_product: PublicKey,
        main_test_wallet_path: str,
        amount: int = 10000000,
    ) -> PublicKey:
        with subprocess.Popen(
            [
                cfg.solend_mock_path,
                f"-v",
                "--url",
                f"{cfg.validator}",
                f"--program",
                f"{self.program_id}",
                f"add-reserve",
                f"--market-owner",
                f"{main_test_wallet_path}",
                f"--source-owner",
                f"{main_test_wallet_path}",
                f"--market",
                f"{lending_market}",
                f"--source",
                f"{source.public_key}",
                f"--amount",
                f"{amount}",
                f"--pyth-price",
                f"{pyth_price}",
                f"--pyth-product",
                f"{pyth_product}",
                f"--max-borrow-rate",
                "99",
                f"--optimal-borrow-rate",
                "98",
                f"--min-borrow-rate",
                "90",
                f"--switchboard-feed",
                "nu11111111111111111111111111111111111111111",
                "--fee-payer",
                f"{main_test_wallet_path}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            stdout, stderr = process.communicate()

            if stderr:
                raise Exception(f"Creating solend reserve failed \n {stderr}")

            parsed_pk = re.search(
                r"Adding reserve ([A-z0-9]{44})", stdout.decode().strip()
            ).group(1)

            return PublicKey(parsed_pk)
