from dataclasses import dataclass
from typing import Any

from based58 import b58encode
from solana.publickey import PublicKey


@dataclass
class AccountSchemaField:
    bytes_length: int

    def parse(self, data: bytes, parsed_values: dict) -> Any:
        raise NotImplementedError()


@dataclass
class PubkeyField(AccountSchemaField):
    bytes_length: int = 32

    def parse(self, data: bytes, parsed_values: dict):
        return PublicKey(b58encode(data).decode("utf-8"))


@dataclass
class IntField(AccountSchemaField):
    def parse(self, data: bytes, parsed_values: dict):
        return int.from_bytes(data, byteorder="little")


@dataclass
class TabulationField(AccountSchemaField):
    def parse(self, data: bytes, parsed_values: dict):
        pass
