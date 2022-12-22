import abc
import copy
import json
from dataclasses import dataclass
from typing import List

from borsh_construct import CStruct
from construct import Container
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.types import RPCResponse
from solana.transaction import AccountMeta
from solana.utils.helpers import decode_byte_string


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


class CStructEntity(abc.ABC):
    CSTRUCT_LAYOUT: CStruct

    @classmethod
    @abc.abstractmethod
    def from_cstruct(cls, struct: CStruct):
        pass

    @classmethod
    def from_rpc_resp(cls, resp: RPCResponse):
        parsed_struct = cls.CSTRUCT_LAYOUT.parse(
            decode_byte_string(resp["result"]["value"]["data"][0])
        )
        return cls.from_cstruct(parsed_struct)


@dataclass
class ReferentialKeys(DataStructure):
    solend_id: PublicKey
    solend_lending_market: PublicKey
    solend_sol_reserve: PublicKey
    solend_st_sol_reserve: PublicKey
    pyth_st_sol_price: PublicKey
    pyth_sol_price: PublicKey
    dex_connector_id: PublicKey
    lido_id: PublicKey
    lido_state: PublicKey
    st_sol_mint: PublicKey
    cst_sol_mint: PublicKey
    slnd_mint: PublicKey
    ldo_mint: PublicKey
    admin_authority: PublicKey
    gas_wallet: PublicKey
    profit_wallet: PublicKey

    def as_dict(self):
        return {k: str(v) for k, v in vars(self).items()}


@dataclass
class LeverageStakingConfigExternal(DataStructure):
    ltv_low: int
    ltv_high: int
    ltv_max: int
    profit_percent: int
    deposit_fee: int
    profit_calc_interval: int
    swap_max_price_impact: int
    gas_refill_max_rate: int
    max_pool_value: int
    csol_safety_factor: int
    max_withdraw: int
    rewards_apr: int
    manual_preferred_stsol_price: int

    def as_dict(self):
        return {
            "ltv_low": self.ltv_low,
            "ltv_high": self.ltv_high,
            "ltv_max": self.ltv_max,
            "profit_percent": self.profit_percent,
            "deposit_fee": self.deposit_fee,
            "profit_calc_interval": self.profit_calc_interval,
            "swap_max_price_impact": self.swap_max_price_impact,
            "gas_refill_max_rate": self.gas_refill_max_rate,
            "max_pool_value": self.max_pool_value,
            "csol_safety_factor": self.csol_safety_factor,
            "max_withdraw": self.max_withdraw,
            "rewards_apr": self.rewards_apr,
            "manual_preferred_stsol_price": self.manual_preferred_stsol_price,
        }

    @classmethod
    def from_parsed_struct(cls, data: Container) -> "LeverageStakingConfigExternal":
        data_as_dict = dict(data)
        del data_as_dict["_io"]
        wallet = PublicKey(bytes(data_as_dict["profit_wallet"]))
        data_as_dict["profit_wallet"] = wallet
        return cls(**data_as_dict)


@dataclass
class DexSettings(DataStructure):
    dex_id: str
    single_swap_vol: int
    slots_to_relax: int

    def as_dict(self):
        return vars(self)

    def __str__(self) -> str:
        return self.dex_id

    def get_dex_index(self) -> int:
        return {"Unknown": 0, "Orca": 1}[self.dex_id]

    def as_log_info(self):
        return json.dumps(vars(self), sort_keys=True, indent=4)


@dataclass
class DexConfig(DataStructure):
    primary_mint: PublicKey  # first mint for exchange
    secondary_mint: PublicKey  # second mint for exchange
    primary_pyth_feed: PublicKey
    secondary_pyth_feed: PublicKey

    dex_settings: List[DexSettings]  # DEX list configs
    mint_owner: Keypair

    def as_dict(self):
        return {
            "primary_mint": bytes(self.primary_mint),
            "secondary_mint": bytes(self.secondary_mint),
            "primary_pyth_feed": bytes(self.primary_pyth_feed),
            "secondary_pyth_feed": bytes(self.secondary_pyth_feed),
            "dex_configs": [el.as_dict() for el in self.dex_settings],
        }

    def as_log_info(self):
        return json.dumps(
            {
                "primary_mint": str(self.primary_mint),
                "secondary_mint": str(self.secondary_mint),
                "primary_pyth_feed": str(self.primary_pyth_feed),
                "secondary_pyth_feed": str(self.secondary_pyth_feed),
                "dex_configs": [el.__str__() for el in self.dex_settings],
            },
            sort_keys=True,
            indent=4,
        )
