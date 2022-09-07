from borsh_construct import (
    U8,
    U64,
    CStruct,
    U16,
    I128,
    I32,
    F32,
    F64,
    U32,
    U128,
    I8,
    I16,
    I64

)

PUB_KEY_TYPE = U8[32]

LS_STATE_ACCOUNT_SCHEMA = CStruct(
    "state_fmt_version" / U8,
    "program_version" / U64,
    "magic" / U16,

    # bumb seed
    "txt_sol_mint" / U8,
    "txt_sol_mint_authority" / U8,
    "operational_authority" / U8,
    "native_sol_wallet" / U8,
    "spl_token_sol_wallet" / U8,
    "txt_sol_wallet" / U8,
    "st_sol_wallet" / U8,
    "cst_sol_wallet" / U8,
    "unwrap_sol_wallet" / U8,
    "obligation" / U8,

    "rebalance_state" / U8,
    "options" / U8,
    "padding" / U8,
    "loan" / U64,
    "withdraw_reserve" / U64,
    "withdraw_queue_length" / U64,
    "exchange_rate_history_length" / U64,

    # ref keys
    "solend_id" / PUB_KEY_TYPE,
    "solend_lending_market" / PUB_KEY_TYPE,
    "solend_sol_reserve" / PUB_KEY_TYPE,
    "solend_st_sol_reserve" / PUB_KEY_TYPE,
    "pyth_st_sol_price" / PUB_KEY_TYPE,
    "pyth_sol_price" / PUB_KEY_TYPE,
    "dex_connector_id" / PUB_KEY_TYPE,
    "lido_id" / PUB_KEY_TYPE,
    "lido_state" / PUB_KEY_TYPE,
    "st_sol_mint" / PUB_KEY_TYPE,
    "cst_sol_mint" / PUB_KEY_TYPE,
    "slnd_mint" / PUB_KEY_TYPE,
    "ldo_mint" / PUB_KEY_TYPE,
    "admin_authority" / PUB_KEY_TYPE,
    "gas_wallet" / PUB_KEY_TYPE,
    "profit_wallet" / PUB_KEY_TYPE,

    # exchange rate
    "computed_at" / U64,
    "txt_sol_supply" / U64,
    "pool_value" / U64,

    # Profit calculator
    "computed_at" / U64,
    "txt_sol_supply" / U64,
    "pool_value" / U64,
    "remaining_amount" / U64,

    # Stats fields
    "pool_value" / U64,
    "pool_value_slot" / U64,
    "ltv" / I128,
    "ltv_slot" / U64,
    "max_observed_ltv" / U64,
    "profit_underfunding_cnt" / U64,

    # Gas limiter
    "last_transfer_amount" / U64,
    "last_transfer_slot" / U64,
    "gas_refill_max_rate" / I128,

    # config
    "ltv_low" / I128,
    "ltv_high" / I128,
    "ltv_max" / I128,
    "profit_percent" / I128,
    "deposit_fee" / I128,
    "profit_calc_interval" / U64,
    "swap_max_price_impact" / I128,
    "max_pool_value" / U64,

    "future_padding" / U8[3424],
)
