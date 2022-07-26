from abc import ABC
from typing import (
    Dict,
    List,
    Tuple,
)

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


class BaseExecutor(ABC):
    INSTRUCTION_ENUM: borsh_construct.Enum

    def __init__(self):
        self.__client = Client(cfg.validator)
        self.__instructions = []

    def _append_instruction(
        self,
        instruction,
        acc_keys: Dict[str, Tuple[PublicKey, bool, bool]],
        data: dict,
    ):
        data = self.INSTRUCTION_ENUM.build(instruction(**data))

        self.__instructions.append(
            TransactionInstruction(
                keys=[
                    AccountMeta(vals[0], is_writable=vals[1], is_signer=vals[2])
                    for k, vals in acc_keys.items()
                ],
                program_id=cfg.program_id,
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
