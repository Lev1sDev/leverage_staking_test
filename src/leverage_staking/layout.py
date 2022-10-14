from borsh_construct import (
    I128,
    U8,
    U32,
    U64,
    CStruct,
    Enum,
    Vec,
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

claim_reward = CStruct(
    "claim_status_index" / U64, "amount" / U64, "proof" / Vec(U8[32])
)

CONTRACT_LAYOUT = Enum(
    "Init" / CStruct("keys" / ref_keys_params, "strategy_config" / strategy_config),
    "SetConfig" / CStruct("strategy_config" / strategy_config),
    "Deposit" / CStruct("amount" / U64),
    "Rebalance" / CStruct("trace_id" / U32),
    "DepositToLido",
    "SwapAndPay",
    "CancelSwap",
    "SetupWithdraw" / CStruct("amount" / U64),
    "ClaimWithdraw",
    "UpdateExchangeRate",
    "ComputeBudget",
    "ResetProfitCalculator",
    "ClaimReward" / claim_reward,
    enum_name="LeveragedStakingInstruction",
)

keys = CStruct(  # size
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
)

exchange_rate = CStruct(
    "computed_at" / U64,
    "txt_sol_supply" / U64,
    "pool_value" / U64,
)

prev_exchange_rate = CStruct(
    "computed_at" / U64,
    "txt_sol_supply" / U64,
    "pool_value" / U64,
)

seeds = CStruct(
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
)

LS_STATE_LAYOUT = CStruct(
    "state_fmt_version" / U8,
    "program_version" / U8[8],
    "magic" / U8[2],
    # seeds
    "seeds" / seeds,
    "rebalance_state" / U8,
    "options" / U8,
    "padding" / U8[1],
    "loan" / U64,
    "withdraw_reserve" / U64,
    "withdraw_queue_length" / U64,
    "exchange_rate_history_length" / U64,
    # ref keys
    "keys" / keys,
    # exchange rate
    "exchange_rate" / exchange_rate,
    # Profit calculator
    "prev_exchange_rate" / prev_exchange_rate,
    "remaining_amount" / U64,
    # Stats fields
    "pool_value" / U64,
    "pool_value_slot" / U64,
    "ltv" / I128,
    "ltv_slot" / U64,
    "max_observed_ltv" / I128,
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
    "future_padding" / U8[3440],
)
