from abc import ABC

from solana.keypair import Keypair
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

    def execute(self, founder_keypair: Keypair):
        if not self._instructions:
            raise ValueError("Executor has no instructions")

        transaction = Transaction(
            fee_payer=founder_keypair.public_key,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=self._instructions,
        )

        result = self.__client.send_transaction(transaction, founder_keypair)

        self.reset()

        return result

    def reset(self):
        self._instructions = []
