from abc import ABC
from typing import List

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.transaction import Transaction

from config import cfg


class BaseExecutor(ABC):
    def __init__(self):
        self.__client = Client(cfg.validator)
        self._instructions = []

    def __get_recent_blockhash(self):
        response = self.__client.get_recent_blockhash()
        return response["result"]["value"]["blockhash"]

    def execute(self, fee_payer: PublicKey, signers: List[Keypair]):
        if not self._instructions:
            raise ValueError("Executor has no instructions")

        transaction = Transaction(
            fee_payer=fee_payer,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=self._instructions,
        )

        result = self.__client.send_transaction(transaction, *signers)

        self.reset()

        return result

    def reset(self):
        self._instructions = []
