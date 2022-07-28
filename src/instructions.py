from borsh_construct import (
    U8,
    U64,
    CStruct,
    Enum,
)

PUB_KEY_TYPE = U8[32]

ref_keys_params = CStruct(
    "pyth_st_sol_price" / PUB_KEY_TYPE,
    "pyth_sol_price" / PUB_KEY_TYPE,
    "st_sol_swap_queue" / PUB_KEY_TYPE,
    "ldo_swap_queue" / PUB_KEY_TYPE,
    "lido_id" / PUB_KEY_TYPE,
    "lido_state" / PUB_KEY_TYPE,
)

strategy_config = CStruct(
    "min_ltv" / U64,
    "max_ltv" / U64,
    "profit_percent" / U64,
    "profit_calc_interval" / U64,
    "max_pool_value" / U64,
    "profit_wallet" / PUB_KEY_TYPE,
)

ls_instructions = Enum(
    "Init" / CStruct("keys" / ref_keys_params, "strategy_config" / strategy_config),
    "SetConfig" / CStruct("strategy_config" / strategy_config),
    "Deposit" / CStruct("amount" / U64),
    "Rebalance",
    "SetupWithdraw" / CStruct("amount" / U64),
    "ClaimWithdraw",
    "UpdateExchangeRate",
    enum_name="LeveragedStakingInstruction",
)
