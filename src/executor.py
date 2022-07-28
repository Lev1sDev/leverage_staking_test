from abc import ABC
from typing import List

import borsh_construct
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.transaction import (
    AccountMeta,
    Transaction,
    TransactionInstruction,
)

from config import cfg
from src.entities import AccountKeysStructure


class BaseExecutor(ABC):
    CONTRACT_LAYOUT: borsh_construct.Enum
    MAIN_PROGRAM_ID: PublicKey

    def __init__(self):
        self.__client = Client(cfg.validator)
        self.__instructions = []

    def _append_instruction(
        self,
        instruction_name: str,
        acc_keys: AccountKeysStructure,
        data: dict,
    ):
        instruction = getattr(self.CONTRACT_LAYOUT.enum, instruction_name)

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

        transaction = Transaction(
            fee_payer=fee_payer,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=self.__instructions,
        )

        result = self.__client.send_transaction(transaction, *signers)
        self.reset()

        return result

    def reset(self):
        self.__instructions = []
