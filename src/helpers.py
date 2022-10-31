import json
import logging
import os
import re
import subprocess
import time

import spl.token.instructions as spl_token
import toml
from borsh_construct import CStruct
from solana import (
    system_program,
    sysvar,
)
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.commitment import Finalized
from solana.rpc.types import (
    RPCResponse,
    TxOpts,
)
from solana.transaction import (
    AccountMeta,
    Transaction,
    TransactionInstruction,
)
from solana.utils.helpers import decode_byte_string
from spl.token import constants as spl_constants
from spl.token._layouts import MINT_LAYOUT
from spl.token.client import Token
from spl.token.constants import WRAPPED_SOL_MINT

from config import (
    CREDS_DIR,
    cfg,
)

from . import utils
from .leverage_staking.layout import SOLEND_LAYOUT

logger = logging.getLogger(__name__)


class SolanaClientMixin:
    def __init__(self):
        self.validator = cfg.validator
        self.client = Client(self.validator)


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
        return self.client.request_airdrop(
            self.public_key, sol_amount, commitment=Finalized
        )

    def air_drop_sol(self, amount: int):
        return self.__air_drop(int(1000000000 * amount))

    def air_drop_lamports(self, amount: int):
        return self.__air_drop(amount)

    def create_spl_token_account(self, payer: Keypair, mint: PublicKey):
        client = Client(cfg.validator)
        tnx = Transaction(fee_payer=payer.public_key)
        tnx.add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=self.keypair.public_key,
                    lamports=Token.get_min_balance_rent_for_exempt_for_account(client),
                    space=spl_constants.ACCOUNT_LEN,
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                )
            )
        )
        tnx.add(
            spl_token.initialize_account(
                spl_token.InitializeAccountParams(
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                    account=self.keypair.public_key,
                    mint=mint,
                    owner=payer.public_key,
                )
            )
        )
        return client.send_transaction(
            tnx,
            payer,
            self.keypair,
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )

    def create_native_spl_token_account(
        self, payer: Keypair, source_transfer_wallet: Keypair, amount: int
    ):
        client = Client(cfg.validator)
        tnx = Transaction(fee_payer=payer.public_key)
        tnx.add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=self.keypair.public_key,
                    lamports=Token.get_min_balance_rent_for_exempt_for_account(client),
                    space=spl_constants.ACCOUNT_LEN,
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                )
            )
        )
        tnx.add(
            system_program.transfer(
                system_program.TransferParams(
                    from_pubkey=source_transfer_wallet.public_key,
                    to_pubkey=self.keypair.public_key,
                    lamports=amount,
                )
            )
        )
        tnx.add(
            spl_token.initialize_account(
                spl_token.InitializeAccountParams(
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                    account=self.keypair.public_key,
                    mint=WRAPPED_SOL_MINT,
                    owner=payer.public_key,
                )
            )
        )
        return client.send_transaction(
            tnx,
            payer,
            source_transfer_wallet,
            self.keypair,
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )

    def create_mint_account(self, payer: Keypair):
        client = Client(cfg.validator)
        tnx = Transaction(fee_payer=payer.public_key)
        tnx.add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=self.keypair.public_key,
                    lamports=Token.get_min_balance_rent_for_exempt_for_mint(client),
                    space=MINT_LAYOUT.sizeof(),
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                )
            )
        )
        tnx.add(
            spl_token.initialize_mint(
                spl_token.InitializeMintParams(
                    program_id=spl_constants.TOKEN_PROGRAM_ID,
                    mint=self.keypair.public_key,
                    decimals=9,
                    mint_authority=payer.public_key,
                )
            )
        )

        return client.send_transaction(
            tnx,
            payer,
            self.keypair,
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )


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

    def get_info(self, schema, is_anchor: bool = False):
        """
        Get account info from solana and parse by current schema
        """
        logger.info(f"Get Account info for key: {self.public_key}")

        client = Client(cfg.validator)
        resp = client.get_account_info(self.public_key)

        data = self.__parse_account_data(resp, schema, is_anchor)

        logger.info(f"Parsed account data:\n {json.dumps(data, indent=4, default=str)}")

        return data

    def __parse_account_data(self, resp: RPCResponse, schema: CStruct, is_anchor: bool):
        try:
            b58decoded = decode_byte_string(resp["result"]["value"]["data"][0])
            if is_anchor:
                # remove anchor account descriptor
                b58decoded = bytearray(b58decoded)[8:]
        except TypeError:
            raise ValueError(f"Account not found")

        return schema.parse(b58decoded)


class PythAccount(SolanaClientMixin):
    PRICE_SPACE = 3312
    PRODUCT_SPACE = 512

    def __init__(
        self,
        oracle_kp: Keypair,
        main_test_wallet: Keypair,
        main_test_wallet_path: str,
        price_seed: str = None,
        product_seed: str = None,
        ref_price: PublicKey = None,
        ref_product: PublicKey = None,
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

        self.start_price_updater(price_addr=price_addr)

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

    def start_price_updater(self, price_addr: PublicKey):
        cmd = " ".join(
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
                "&",
            ]
        )

        subprocess.call(cmd, shell=True)

    def show_price(self, price_addr: PublicKey):
        with subprocess.Popen(
            [
                cfg.pyth_mock_path,
                f"-u",
                f"{cfg.validator}",
                f"-a",
                f"{self.main_test_wallet_path}",
                f"-o",
                f"{self.oracle_kp.public_key}",
                f"show-price",
                f"--price-key",
                f"{price_addr}",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            stdout, stderr = process.communicate()

            if stderr:
                raise Exception(f"Show price failed \n {stderr}")

            sol_price = re.search(r"price: .*?(\d+)", stdout.decode().strip()).group(1)

            return int(sol_price) * (10**-8)


class Solend(SolanaClientMixin):
    def __init__(self, program_id: PublicKey):
        super().__init__()
        self.program_id = program_id
        self.__client = Client(cfg.validator)

    def __get_recent_blockhash(self):
        response = self.__client.get_recent_blockhash()
        return response["result"]["value"]["blockhash"]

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
        source: PublicKey,
        pyth_price: PublicKey,
        pyth_product: PublicKey,
        main_test_wallet_path: str,
        amount: int = 10000000,
    ) -> PublicKey:

        """
        OUTPUT=$(
  /home/sol/solend-mock -v \
        --url $SOLANA_CLUSTER \
        --program $SOLEND_PROGRAM add-reserve \
        --market-owner $USER_KEYPAIR \
        --source-owner=$USER_KEYPAIR \
        --market $LENDING_MARKET \
        --source $USER_SOL_TOKEN_ACCOUNT \
        --amount 10000000 \
        --pyth-price $SOL_PRICE_ADDR \
        --pyth-product $SOL_PRODUCT_ADDR \
        --max-borrow-rate 99 \
        --optimal-borrow-rate 98 \
        --min-borrow-rate 90 \
        --switchboard-feed "nu11111111111111111111111111111111111111111"
    )
        """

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
                f"{source}",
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

    def refresh_reserve(
        self,
        fee_payer: Keypair,
        reserve: PublicKey,
        reserve_liquidity_oracle: PublicKey,
        reserve_liquidity_switchboard_oracle: PublicKey,
    ):
        instruction = getattr(SOLEND_LAYOUT.enum, "RefreshReserve")
        data = {}
        data = SOLEND_LAYOUT.build(instruction(**data))
        acc_keys = [
            AccountMeta(reserve, is_writable=True, is_signer=False),
            AccountMeta(reserve_liquidity_oracle, is_writable=False, is_signer=False),
            AccountMeta(
                reserve_liquidity_switchboard_oracle, is_writable=False, is_signer=False
            ),
            AccountMeta(sysvar.SYSVAR_CLOCK_PUBKEY, is_writable=False, is_signer=False),
        ]
        instruction = TransactionInstruction(
            keys=acc_keys,
            program_id=self.program_id,
            data=data,
        )
        transaction = Transaction(
            fee_payer=fee_payer.public_key,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=[
                instruction,
            ],
        )

        resp = self.__client.send_transaction(
            transaction,
            fee_payer,
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )
        return resp

    def refresh_obligation(
        self,
        fee_payer: Keypair,
        obligation: PublicKey,
        deposit_reserve: PublicKey = None,
        borrow_reserve: PublicKey = None,
    ):
        instruction = getattr(SOLEND_LAYOUT.enum, "RefreshObligation")
        data = {}
        data = SOLEND_LAYOUT.build(instruction(**data))
        acc_keys = [
            AccountMeta(obligation, is_writable=True, is_signer=False),
            AccountMeta(sysvar.SYSVAR_CLOCK_PUBKEY, is_writable=False, is_signer=False),
        ]
        if deposit_reserve:
            acc_keys.append(
                AccountMeta(deposit_reserve, is_writable=False, is_signer=False),
            )
        if borrow_reserve:
            acc_keys.append(
                AccountMeta(borrow_reserve, is_writable=False, is_signer=False),
            )
        instruction = TransactionInstruction(
            keys=acc_keys,
            program_id=self.program_id,
            data=data,
        )
        transaction = Transaction(
            fee_payer=fee_payer.public_key,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=[
                instruction,
            ],
        )

        resp = self.__client.send_transaction(
            transaction,
            fee_payer,
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )
        return resp


class LSbot(SolanaClientMixin):
    def __init__(
        self,
        lsbot_mock_path: str,
        ls_program_id: Keypair,
        gas_wallet_path: str,
        whirpool_id: Keypair,
        whirpool_pool: PublicKey,
        main_test_wallet_path: str,
    ):
        super().__init__()
        self.lsbot_mock_path = lsbot_mock_path
        self.ls_program_id = ls_program_id.public_key
        self.gas_keypair = gas_wallet_path
        self.whirpool_id = whirpool_id.public_key
        self.whirpool_pool = whirpool_pool
        self.main_test_wallet_path = main_test_wallet_path
        self.log_config = os.path.join(CREDS_DIR, "logging_settings.toml")
        self.output = os.path.join(CREDS_DIR, "lsbot_output.txt")
        self.__process = None

    def kill(self):
        logger.info(f"Killing lsbot")
        self.__process.kill()
        self.__process.wait()
        self.__process = None

    def run(self, ls_state: PublicKey):
        logger.info(f"Start lsbot")

        with open(self.log_config) as f:
            log_file_path = toml.load(f)["log_file"]
            if os.path.exists(log_file_path):
                os.remove(log_file_path)

        process = subprocess.Popen(
            [
                self.lsbot_mock_path,
                f"--program-id",
                f"{self.ls_program_id}",
                "-u",
                f"{self.validator}",
                f"-k",
                f"{self.gas_keypair}",
                f"--log-config",
                f"{self.log_config}",
                f"--state",
                f"{ls_state}",
                f"--whirlpool-id",
                f"{self.whirpool_id}",
                f"--whirlpool-pool",
                f"{self.whirpool_pool}",
                f"--uer-period",
                f"10",
                f"--test-wallets-authority",
                f"{self.main_test_wallet_path}",
            ],
            stdout=subprocess.DEVNULL,
        )
        time.sleep(5)
        poll = process.poll()
        if poll is not None:
            raise Exception(f"Starting lsbot failed, exit code: {poll}")
        self.__process = process
        logger.info(f"Success starting lsbot, process id: {self.__process.pid}")

    def restart(self, ls_state: PublicKey):
        logger.info(f"Restarting lsbot")
        self.kill()
        self.run(ls_state)

    @property
    def is_sleep(self):
        return self.__process is None
