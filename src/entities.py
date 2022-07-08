import abc
from dataclasses import dataclass
from typing import List

from borsh_construct import (
    U64,
    CStruct,
    String,
)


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
    solend_id: str
    solend_lending_market: str
    solend_sol_reserve: str
    solend_st_sol_reserve: str
    solend_obligation: str
    pyth_st_sol_price: str
    st_sol_swap_queue: str
    ldo_swap_queue: str
    lido_id: str
    lido_state: str
    admin_authority: str

    @classmethod
    def get_structure(cls) -> CStruct:
        return CStruct(
            "solend_id" / String,
            "solend_lending_market" / String,
            "solend_sol_reserve" / String,
            "solend_st_sol_reserve" / String,
            "solend_obligation" / String,
            "pyth_st_sol_price" / String,
            "st_sol_swap_queue" / String,
            "ldo_swap_queue" / String,
            "lido_id" / String,
            "lido_state" / String,
            "admin_authority" / String,
        )


@dataclass
class LeverageStakingConfigExternal(DataStructure):
    min_ltv: List[int]
    max_ltv: List[int]
    profit_percent: List[int]
    profit_calc_interval: List[int]
    max_pool_value: List[int]
    profit_wallet: String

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
