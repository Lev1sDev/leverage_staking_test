import abc
import copy
from dataclasses import dataclass
from typing import List

from construct import Container
from solana.publickey import PublicKey
from solana.transaction import AccountMeta


class DataStructure(abc.ABC):
    @abc.abstractmethod
    def as_dict(self):
        pass

    def copy(self) -> "DataStructure":
        return copy.deepcopy(self)


class AccountKeysStructure(abc.ABC):
    @abc.abstractmethod
    def as_account_keys(self) -> List[AccountMeta]:
        pass

    def as_dict(self):
        return {k: str(v) for k, v in vars(self).items()}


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

    def as_dict(self):
        return {k: str(v) for k, v in vars(self).items()}


@dataclass
class LeverageStakingConfigExternal(DataStructure):
    min_ltv: int
    max_ltv: int
    profit_percent: int
    profit_calc_interval: int
    max_pool_value: int
    profit_wallet: PublicKey

    def as_dict(self):
        return {
            "min_ltv": self.min_ltv,
            "max_ltv": self.max_ltv,
            "profit_percent": self.profit_percent,
            "profit_calc_interval": self.profit_calc_interval,
            "max_pool_value": self.max_pool_value,
            "profit_wallet": bytes(self.profit_wallet),
        }

    @classmethod
    def from_parsed_struct(cls, data: Container) -> "LeverageStakingConfigExternal":
        data_as_dict = dict(data)
        del data_as_dict["_io"]
        wallet = PublicKey(bytes(data_as_dict["profit_wallet"]))
        data_as_dict["profit_wallet"] = wallet
        return cls(**data_as_dict)
