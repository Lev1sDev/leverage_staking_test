from borsh_construct import (
    U8,
    U64,
    CStruct,
    Enum,
    I128,
    F64,
    U128,
    F32,
    U32
)
from construct import Float64b
from spl.token._layouts import (  # noqa
    ACCOUNT_LAYOUT as SPL_TOKEN_ACCOUNT_LAYOUT,
)
from decimal import Decimal
PUB_KEY_TYPE = U8[32]
Decimal9 = U32[8]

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
    "ltv_low" / Decimal9,
    "ltv_high" / Decimal9,
    "ltv_max" / Decimal9,
    "profit_percent" / Decimal9,
    "deposit_fee" / Decimal9,
    "profit_calc_interval" / U64,
    "swap_max_price_impact" / Decimal9,
    "gas_refill_max_rate" / Decimal9,
    "max_pool_value" / U64,
)

CONTRACT_LAYOUT = Enum(
    "Init" / CStruct("strategy_config" / strategy_config, "keys" / ref_keys_params),
    "SetConfig" / CStruct("strategy_config" / strategy_config),
    "Deposit" / CStruct("amount" / U64),
    "Rebalance",
    "SetupWithdraw" / CStruct("amount" / U64),
    "ClaimWithdraw",
    "UpdateExchangeRate",
    enum_name="LeveragedStakingInstruction",
)
