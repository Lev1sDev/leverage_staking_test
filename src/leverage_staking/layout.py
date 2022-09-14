from borsh_construct import (
    U8,
    U64,
    U32,
    CStruct,
    Enum
)
from spl.token._layouts import (  # noqa
    ACCOUNT_LAYOUT as SPL_TOKEN_ACCOUNT_LAYOUT,
)

PUB_KEY_TYPE = U8[32]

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
    "ltv_low" / U64,
    "ltv_high" / U64,
    "ltv_max" / U64,
    "profit_percent" / U64,
    "deposit_fee" / U64,
    "profit_calc_interval" / U64,
    "swap_max_price_impact" / U64,
    "gas_refill_max_rate" / U64,
    "max_pool_value" / U64,
)

CONTRACT_LAYOUT = Enum(
    "Init" / CStruct("keys" / ref_keys_params, "strategy_config" / strategy_config),
    "SetConfig" / CStruct("strategy_config" / strategy_config),
    "Deposit" / CStruct("amount" / U64),
    "Rebalance" / CStruct("trace_id" / U32),
    "DepositToLido",
    "SwapAndPay",
    "SetupWithdraw" / CStruct("amount" / U64),
    "ClaimWithdraw",
    "UpdateExchangeRate",
    "ComputeBudget",
    enum_name="LeveragedStakingInstruction",
)
