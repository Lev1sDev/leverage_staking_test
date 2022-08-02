from borsh_construct import (
    U8,
    U64,
    CStruct,
    Enum,
    Vec,
)

PUB_KEY_TYPE = U8[32]
INT_TYPE = U64

ref_keys_params = CStruct(
    "pyth_st_sol_price" / PUB_KEY_TYPE,
    "pyth_sol_price" / PUB_KEY_TYPE,
    "st_sol_swap_queue" / PUB_KEY_TYPE,
    "ldo_swap_queue" / PUB_KEY_TYPE,
    "lido_id" / PUB_KEY_TYPE,
    "lido_state" / PUB_KEY_TYPE,
)

strategy_config = CStruct(
    "min_ltv" / INT_TYPE,
    "max_ltv" / INT_TYPE,
    "profit_percent" / INT_TYPE,
    "profit_calc_interval" / INT_TYPE,
    "max_pool_value" / INT_TYPE,
    "profit_wallet" / PUB_KEY_TYPE,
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

LS_STATE_ACCOUNT_LAYOUT = CStruct(
    "keys"
    / CStruct(
        "solend_id" / PUB_KEY_TYPE,
        "solend_lending_market" / PUB_KEY_TYPE,
        "solend_sol_reserve" / PUB_KEY_TYPE,
        "solend_st_sol_reserve" / PUB_KEY_TYPE,
        "pyth_st_sol_price" / PUB_KEY_TYPE,
        "pyth_sol_price" / PUB_KEY_TYPE,
        "st_sol_swap_queue" / PUB_KEY_TYPE,
        "ldo_swap_queue" / PUB_KEY_TYPE,
        "lido_id" / PUB_KEY_TYPE,
        "lido_state" / PUB_KEY_TYPE,
        "st_sol_mint" / PUB_KEY_TYPE,
        "admin_authority" / PUB_KEY_TYPE,
    ),
    "seeds"
    / CStruct(
        "txt_sol_mint" / INT_TYPE,
        "txt_sol_mint_authority" / INT_TYPE,
        "operational_authority" / INT_TYPE,
        "txt_sol_wallet" / INT_TYPE,
        "st_sol_wallet" / INT_TYPE,
        "obligation" / INT_TYPE,
    ),
    "withdraw_queue"
    / CStruct(
        "queue" / Vec(INT_TYPE),
    ),
    "exchange_rate"
    / CStruct(
        "computed_at" / INT_TYPE,
        "txt_sol_supply" / INT_TYPE,
        "pool_value" / INT_TYPE,
    ),
    "config" / strategy_config,
)
