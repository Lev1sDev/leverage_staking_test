from abc import ABC

from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.transaction import Transaction

from config import cfg


class BaseExecutor(ABC):
    def __init__(self):
        self.__client = Client(cfg.validator)
        self.__instructions = []

    def __get_recent_blockhash(self):
        response = self.__client.get_recent_blockhash()
        return response["result"]["value"]["blockhash"]

    def execute(self, fee_payer: PublicKey):
        if not self.__instructions:
            raise ValueError("Executor has no instructions")

        transaction = Transaction(
            fee_payer=fee_payer,
            recent_blockhash=self.__get_recent_blockhash(),
            instructions=self.__instructions,
        )

        result = self.__client.send_transaction(transaction)

        self.reset()

        return result

    def reset(self):
        self.__instructions = []
