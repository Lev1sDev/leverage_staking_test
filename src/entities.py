import abc
from dataclasses import dataclass

from solana.publickey import PublicKey


class DataStructure(abc.ABC):
    @abc.abstractmethod
    def as_dict(self):
        pass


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
        pw = str(self.profit_wallet)
        return {
            "min_ltv": self.min_ltv,
            "max_ltv": self.max_ltv,
            "profit_percent": self.profit_percent,
            "profit_calc_interval": self.profit_calc_interval,
            "max_pool_value": self.max_pool_value,
            "profit_wallet": pw,
        }


@dataclass
class ReferentialKeysParams(DataStructure):
    pyth_st_sol_price: PublicKey
    pyth_sol_price: PublicKey
    st_sol_swap_queue: PublicKey
    ldo_swap_queue: PublicKey
    lido_id: PublicKey
    lido_state: PublicKey

    def as_dict(self):
        return {k: str(v) for k, v in vars(self).items()}
