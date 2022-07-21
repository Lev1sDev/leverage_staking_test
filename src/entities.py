import abc
from dataclasses import dataclass

from borsh_construct import (
    U64,
    CStruct,
    String,
)
from solana.publickey import PublicKey


class DataStructure(abc.ABC):
    @classmethod
    @abc.abstractmethod
    def get_structure(cls) -> CStruct:
        pass

    def serialize(self) -> bytes:
        return self.get_structure().build(vars(self))

    @classmethod
    def parse(cls, data: bytes) -> "DataStructure":
        parsed_data = cls.get_structure().parse(data)
        del parsed_data["_io"]
        return cls(**parsed_data)


@dataclass
class ReferentialKeys(DataStructure):
    solend_id: PublicKey
    solend_lending_market: PublicKey
    solend_sol_reserve: PublicKey
    solend_st_sol_reserve: PublicKey
    pyth_st_sol_price: PublicKey
    pyth_sol_price: PublicKey
    st_sol_swap_queue: PublicKey
    ldo_swap_queue: PublicKey
    lido_id: PublicKey
    lido_state: PublicKey
    st_sol_mint: PublicKey
    admin_authority: PublicKey

    @classmethod
    def get_structure(cls) -> CStruct:
        return CStruct(
            "solend_id" / String,
            "solend_lending_market" / String,
            "solend_sol_reserve" / String,
            "solend_st_sol_reserve" / String,
            "pyth_st_sol_price" / String,
            "pyth_sol_price" / String,
            "st_sol_swap_queue" / String,
            "ldo_swap_queue" / String,
            "lido_id" / String,
            "lido_state" / String,
            "st_sol_mint" / String,
            "admin_authority" / String,
        )


@dataclass
class LeverageStakingConfigExternal(DataStructure):
    min_ltv: float
    max_ltv: float
    profit_percent: float
    profit_calc_interval: float
    max_pool_value: float
    profit_wallet: PublicKey

    @classmethod
    def get_structure(cls) -> CStruct:
        return CStruct(
            "min_ltv" / U64,
            "max_ltv" / U64,
            "profit_percent" / U64,
            "profit_calc_interval" / U64,
            "max_pool_value" / U64,
            "profit_wallet" / String,
        )
