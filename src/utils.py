import json
import logging
import time
from typing import (
    Any,
    Dict,
    Mapping,
    Union,
)

from solana import system_program
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.core import RPCException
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

logger = logging.getLogger(__name__)


def wait_transaction_finalized(signature: str):
    """
    Wait transaction status finalized
    """
    client = Client(cfg.validator)
    while True:
        resp = client.get_signature_statuses([signature])
        status_data = resp["result"]["value"][0]

        if status_data and status_data["confirmationStatus"] == "finalized":
            break

        time.sleep(1)

    return status_data


def air_drop_for_account(sol_amount: Union[int, float], kp: Keypair = None) -> Keypair:
    kp = kp or Keypair.generate()

    client = Client(cfg.validator)
    resp = client.request_airdrop(kp.public_key, int(1000000000 * sol_amount))

    wait_transaction_finalized(resp["result"])

    return kp


def mint_tokens(
    payer: Keypair,
    mint: Keypair,
    dest: PublicKey,
    mint_authority: PublicKey,
    amount: int,
):
    tnx = Transaction(fee_payer=payer.public_key,).add(
        spl_instructions.mint_to(
            spl_instructions.MintToParams(
                dest=dest,
                mint=mint.public_key,
                amount=amount,
                program_id=spl_constance.TOKEN_PROGRAM_ID,
                mint_authority=mint_authority,
            )
        )
    )

    resp = Client(cfg.validator).send_transaction(tnx, payer)

    wait_transaction_finalized(resp["result"])


def create_native_account(
    account: Keypair, payer: Keypair, space: int, balance: int = None
) -> Keypair:
    client = Client(cfg.validator)

    tnx = Transaction(fee_payer=payer.public_key,).add(
        system_program.create_account(
            system_program.CreateAccountParams(
                from_pubkey=payer.public_key,
                new_account_pubkey=account.public_key,
                lamports=balance
                or client.get_minimum_balance_for_rent_exemption(space)["result"],
                space=space,
                program_id=system_program.SYS_PROGRAM_ID,
            )
        )
    )

    resp = Client(cfg.validator).send_transaction(tnx, payer)

    wait_transaction_finalized(resp["result"])

    return account


def create_spl_token_mint(payer: Keypair, mint: Keypair, mint_authority: PublicKey):
    client = Client(cfg.validator)

    logger.info(f"Spl token create token: {mint.public_key}")

    tnx = (
        Transaction(fee_payer=payer.public_key)
        .add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=mint.public_key,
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
                    mint=mint.public_key,
                    decimals=9,
                    mint_authority=mint_authority,
                    freeze_authority=None,
                )
            )
        )
    )

    resp = client.send_transaction(tnx, payer, mint)

    wait_transaction_finalized(resp["result"])


def create_spl_wallet(account: Keypair, payer: Keypair, mint: PublicKey):
    client = Client(cfg.validator)

    tnx = (
        Transaction(fee_payer=payer.public_key)
        .add(
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=payer.public_key,
                    new_account_pubkey=account.public_key,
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
                    account=account.public_key,
                    mint=mint,
                    owner=payer.public_key,
                )
            )
        )
    )

    resp = client.send_transaction(tnx, payer, account)

    return resp


def get_account_info(
    pub_key: PublicKey, schema: Mapping[str, AccountSchemaField]
) -> Dict[str, Any]:
    """
    Get account info from solana and parse by current schema
    """
    logger.info(f"Get Account info for key: {pub_key}")
    client = Client(cfg.validator)
    resp = client.get_account_info(pub_key)

    data = parse_account_data(resp, schema)

    logger.info(
        f"Parsed account data:\n {json.dumps(data, sort_keys=True, indent=4, default=str)}"
    )

    return data


def parse_account_data(
    resp,
    schema: Mapping[str, AccountSchemaField],
) -> Dict[str, Any]:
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


def prepare_rpc_exception(exc: RPCException) -> str:
    return json.dumps(exc.args[0], sort_keys=True, indent=4)
