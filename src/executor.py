import json
import logging
import time
from abc import ABC
from typing import List

import borsh_construct
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.commitment import Finalized
from solana.rpc.types import TxOpts
from solana.transaction import (
    Transaction,
    TransactionInstruction,
)

from config import cfg
from src.entities import AccountKeysStructure

logger = logging.getLogger(__name__)


class BaseExecutor(ABC):
    CONTRACT_LAYOUT: borsh_construct.Enum
    MAIN_PROGRAM_ID: PublicKey

    def __init__(self, sleep_timeout: int = 0):
        self.__client = Client(cfg.validator)
        self.__instructions = []
        self.__sleep_timeout = sleep_timeout

    def _append_instruction(
        self,
        instruction_name: str,
        acc_keys: AccountKeysStructure,
        data: dict,
    ):
        instruction = getattr(self.CONTRACT_LAYOUT.enum, instruction_name)

        logger.info(
            (
                f"Append instruction {instruction_name} with: \n"
                f"Account Keys: \n {acc_keys.as_account_keys()} \n"
                f"Data: \n {json.dumps(data, sort_keys=True, indent=4, default=str)}"
            )
        )

        data = self.CONTRACT_LAYOUT.build(instruction(**data))

        self.__instructions.append(
            TransactionInstruction(
                keys=acc_keys.as_account_keys(),
                program_id=self.MAIN_PROGRAM_ID,
                data=data,
            )
        )

    def __get_recent_blockhash(self):
        response = self.__client.get_recent_blockhash()
        return response["result"]["value"]["blockhash"]

    def execute(self, fee_payer: PublicKey, signers: List[Keypair]):
        if not self.__instructions:
            raise ValueError("Executor has no instructions")

        logger.info(
            (
                f"Execute transaction with:\n"
                f"Fee Payer: {fee_payer}\n"
                f"Signers: {fee_payer}\n"
            )
        )

        transaction = Transaction(
            fee_payer=fee_payer,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=self.__instructions,
        )

        resp = self.__client.send_transaction(
            transaction,
            *set(signers),
            opts=TxOpts(skip_confirmation=False, preflight_commitment=Finalized),
        )

        logger.info(f"Transaction success - signature: {resp['result']}")

        if self.__sleep_timeout:
            time.sleep(10)

        self.reset()

        return resp

    def reset(self):
        self.__instructions = []
