from borsh_construct import (
    U8,
    U64,
    CStruct,
    Enum,
)
from spl.token._layouts import (  # noqa
    ACCOUNT_LAYOUT as SPL_TOKEN_ACCOUNT_LAYOUT,
)

PUB_KEY_TYPE = U8[32]
INT_TYPE = U64

ref_keys_params = CStruct(
    "pyth_st_sol_price" / PUB_KEY_TYPE,
    "pyth_sol_price" / PUB_KEY_TYPE,
    "dex_connector_id" / PUB_KEY_TYPE,
    "ldo_mint" / PUB_KEY_TYPE,
    "slnd_mint" / PUB_KEY_TYPE,
    "lido_id" / PUB_KEY_TYPE,
    "lido_state" / PUB_KEY_TYPE,
    "gas_wallet" / PUB_KEY_TYPE,
    "profit_wallet" / PUB_KEY_TYPE,
)

strategy_config = CStruct(
    "ltv_low" / INT_TYPE,
    "ltv_high" / INT_TYPE,
    "ltv_max" / INT_TYPE,
    "profit_percent" / INT_TYPE,
    "profit_calc_interval" / INT_TYPE,
    "swap_max_price_impact" / INT_TYPE,
    "gas_refill_max_rate" / INT_TYPE,
    "max_pool_value" / INT_TYPE,
)

CONTRACT_LAYOUT = Enum(
    "Init" / CStruct("keys" / ref_keys_params, "strategy_config" / strategy_config),
    "SetConfig" / CStruct("strategy_config" / strategy_config),
    "Deposit" / CStruct("amount" / INT_TYPE),
    "Rebalance",
    "SetupWithdraw" / CStruct("amount" / INT_TYPE),
    "ClaimWithdraw",
    "UpdateExchangeRate",
    enum_name="LeveragedStakingInstruction",
)
