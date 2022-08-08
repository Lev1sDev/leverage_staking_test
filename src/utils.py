import base64
import json
import logging
import time
from typing import (
    Any,
    Dict,
    Mapping,
)

from borsh_construct import CStruct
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


def create_new_account(
    main_account: Keypair, program_id: PublicKey, lamports: int = None, space: int = 1
):
    client = Client(cfg.validator)

    if not lamports:
        lamports = client.get_minimum_balance_for_rent_exemption(space)["result"]

    new_account = Keypair()

    transaction = Transaction(
        fee_payer=main_account.public_key,
        recent_blockhash=client.get_recent_blockhash()["result"]["value"]["blockhash"],
        instructions=[
            # create native account
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=main_account.public_key,
                    new_account_pubkey=new_account.public_key,
                    lamports=lamports,
                    space=space,
                    program_id=system_program.SYS_PROGRAM_ID,
                )
            ),
            # assign account to current program_id
            system_program.assign(
                system_program.AssignParams(
                    account_pubkey=new_account.public_key,
                    program_id=program_id,
                )
            ),
        ],
    )

    client.send_transaction(transaction, main_account, new_account)

    logger.info("Waiting 15 seconds while account has been created in cluster")
    time.sleep(15)

    return new_account


def create_spl_token_account(main_account: Keypair, mint: PublicKey) -> Keypair:
    logger.info(
        (
            f"Create spl txt sol account \n {main_account}"
            f"Main account: {main_account}\n"
            f"Mint: {mint}"
        )
    )

    client = Client(cfg.validator)

    new_account = create_new_account(
        main_account, spl_constance.TOKEN_PROGRAM_ID, space=spl_constance.ACCOUNT_LEN
    )

    transaction = Transaction(
        fee_payer=main_account.public_key,
        recent_blockhash=client.get_recent_blockhash()["result"]["value"]["blockhash"],
        instructions=[
            # create spl account
            spl_instructions.initialize_account(
                spl_instructions.InitializeAccountParams(
                    program_id=spl_constance.TOKEN_PROGRAM_ID,
                    account=new_account.public_key,
                    mint=mint,
                    owner=main_account.public_key,
                )
            ),
        ],
    )

    client.send_transaction(transaction, main_account)

    logger.info("Waiting 15 seconds while spl account has been initialized in cluster")
    time.sleep(15)

    return new_account


def get_account_info(pub_key: PublicKey, schema: Mapping[str, AccountSchemaField]):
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
