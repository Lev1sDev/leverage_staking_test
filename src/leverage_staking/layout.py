from borsh_construct import (
    I128,
    U8,
    U16,
    U32,
    U64,
    U128,
    Bool,
    CStruct,
    Enum,
    Option,
    String,
    Vec,
)
from spl.token._layouts import (  # noqa
    ACCOUNT_LAYOUT as SPL_TOKEN_ACCOUNT_LAYOUT,
)

PUB_KEY_TYPE = U8[32]
DECIMAL = U128


ref_keys_params = CStruct(
    "pyth_st_sol_price" / PUB_KEY_TYPE,
    "pyth_sol_price" / PUB_KEY_TYPE,
    "dex_connector_id" / PUB_KEY_TYPE,
    "ltv_admin" / PUB_KEY_TYPE,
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
    "csol_safety_factor" / U64,
    "max_withdraw" / U64,
    "rewards_apr" / U64,
    "manual_preferred_stsol_price" / Option(U64),
)

claim_reward = CStruct(
    "claim_status_index" / U64, "amount" / U64, "proof" / Vec(U8[32])
)

creator = CStruct(
    "address" / PUB_KEY_TYPE,
    "verified" / Bool,
    "share" / U8,
)

collection = CStruct(
    "verified" / Bool,
    "key" / PUB_KEY_TYPE,
)

uses = CStruct(
    "use_method" / Enum("Burn", "Multiple", "Single", enum_name="UseMethod"),
    "remaining" / U64,
    "total" / U64,
)

data_v2 = CStruct(
    "name" / String,
    "symbol" / String,
    "uri" / String,
    "seller_fee_basis_points" / U16,
    "creators" / Option(Vec(creator)),
    "collection" / Option(collection),
    "uses" / Option(uses),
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
    "InitInvest",
    "Invest" / CStruct("amount" / U64),
    "Harvest",
    "Deinvest",
    "SetRefKeys" / CStruct("keys" / ref_keys_params),
    "SetTxtMetadata" / CStruct("metadata" / data_v2),
    "SetRewardsTs" / CStruct("timestamp" / U64),
    "ClearTxtRateHistory",
    "ModifySwap",
    enum_name="LeveragedStakingInstruction",
)

SOLEND_LAYOUT = Enum(
    "InitLendingMarket"
    / CStruct("owner" / PUB_KEY_TYPE, "quote_currency" / PUB_KEY_TYPE),
    "SetLendingMarketOwner",
    "InitReserve",
    "RefreshReserve",
    "DepositReserveLiquidity" / CStruct("liquidity_amount" / U64),
    "RedeemReserveCollateral",
    "InitObligation",
    "RefreshObligation",
    "DepositObligationCollateral",
    "WithdrawObligationCollateral",
    "BorrowObligationLiquidity" / CStruct("liquidity_amount" / U64),
    "RepayObligationLiquidity" / CStruct("liquidity_amount" / U64),
    "LiquidateObligation" / CStruct("liquidity_amount" / U64),
    "FlashLoan",
    "DepositReserveLiquidityAndObligationCollateral"
    / CStruct("liquidity_amount" / U64),
    "WithdrawObligationCollateralAndRedeemReserveLiquidity",
    "UpdateReserveConfig",
    "FlashBorrowReserveLiquidity",
    "FlashRepayReserveLiquidity",
    enum_name="LendingInstruction",
)

REBALANCE_STATE_LAYOUT = Enum(
    "Initial",
    "Active",
    "NeedLidoDeposit",
    "NeedSolendDeposit",
    "NeedSolendWithdrawForGas",
    "NeedRepay",
    "NeedSwap",
    "NeedSwapForWithdraw",
    "NeedSwapForProfitTaking",
    "NeedSwapForGas",
    "AwaitSwap",
    "AwaitSwapForWithdraw",
    "AwaitSwapForGas",
    "AwaitSwapForProfitTaking",
    enum_name="RebalanceState",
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

keys2 = CStruct(
    "c_sol_mint" / PUB_KEY_TYPE,
    "ltv_admin" / PUB_KEY_TYPE,
    "txt_sol_metadata" / PUB_KEY_TYPE,
    "free_for_use3" / PUB_KEY_TYPE,
    "free_for_use4" / PUB_KEY_TYPE,
    "free_for_use5" / PUB_KEY_TYPE,
    "free_for_use6" / PUB_KEY_TYPE,
    "free_for_use7" / PUB_KEY_TYPE,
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

seeds2 = CStruct(
    "c_sol_wallet" / U8,
    "free_for_use1" / U8,
    "free_for_use2" / U8,
    "free_for_use3" / U8,
    "free_for_use4" / U8,
    "free_for_use5" / U8,
    "free_for_use6" / U8,
    "free_for_use7" / U8,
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
    "withdraw_amount_txt" / U64,
    "reserved" / U64,
    "withdraw_amount_sol" / U64,
    "exchange_rate_history_length" / U64,
    # ref keys
    "keys" / keys,
    # exchange rate
    "exchange_rate" / exchange_rate,
    # Profit calculator
    "prev_exchange_rate" / prev_exchange_rate,
    "prev_profit_amount" / U64,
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
    # withdrawn SOL invest support
    "invested" / U64,
    "pending_withdrawal" / U64,
    "keys2" / keys2,
    "seeds2" / seeds2,
    "max_withdraw" / U64,
    "csol_safety_factor" / I128,
    # justice fee related fields
    "rewards_apr" / I128,
    "last_rewards_ts" / U64,
    # emergancy mode related fields
    "manual_preferred_dex_price" / I128,
    "exchange_rate_justice_fee_rate" / I128,
    "prev_exchange_rate_justice_fee_rate" / I128,
    "future_padding" / U8[3016],
)


LENDING_MARKET_LAYOUT = CStruct(
    "version" / U8,
    "bump_seed" / U8,
    "owner" / PUB_KEY_TYPE,
    "quote_currency" / U8[32],
    "token_program_id" / PUB_KEY_TYPE,
    "oracle_program_id" / PUB_KEY_TYPE,
    "switchboard_oracle_program_id" / PUB_KEY_TYPE,
)


last_update = CStruct(
    "slot" / U64,
    "stale" / Bool,
)

reserve_liquidity = CStruct(
    "mint_pubkey" / PUB_KEY_TYPE,
    "mint_decimals" / U8,
    "supply_pubkey" / PUB_KEY_TYPE,
    "pyth_oracle_pubkey" / PUB_KEY_TYPE,
    "switchboard_oracle_pubkey" / PUB_KEY_TYPE,
    "available_amount" / U64,
    "borrowed_amount_wads" / U8[12],
    "cumulative_borrow_rate_wads" / U8[12],
    "accumulated_protocol_fees_wads" / U8[12],
    "market_price" / U8[12],
)

reserve_collateral = CStruct(
    "mint_pubkey" / PUB_KEY_TYPE,
    "mint_total_supply" / U64,
    "supply_pubkey" / PUB_KEY_TYPE,
)

reserve_fees = CStruct(
    "borrow_fee_wad" / U64,
    "flash_loan_fee_wad" / U64,
    "host_fee_percentage" / U8,
)

reserve_config = CStruct(
    "optimal_utilization_rate" / U8,
    "loan_to_value_ratio" / U8,
    "liquidation_bonus" / U8,
    "liquidation_threshold" / U8,
    "min_borrow_rate" / U8,
    "optimal_borrow_rate" / U8,
    "max_borrow_rate" / U8,
    "fees" / reserve_fees,
    "deposit_limit" / U64,
    "borrow_limit" / U64,
    "fee_receiver" / PUB_KEY_TYPE,
    "protocol_liquidation_fee" / U8,
    "protocol_take_rate" / U8,
)

RESERVE_LAYOUT = CStruct(
    "version" / U8,
    "last_update" / last_update,
    "lending_market" / PUB_KEY_TYPE,
    "liquidity" / reserve_liquidity,
    "collateral" / reserve_collateral,
    "config" / reserve_config,
)

OBLIGATION_LAYOUT = CStruct(
    "version" / U8,
    "last_update" / last_update,
    "lending_market" / PUB_KEY_TYPE,
    "owner" / PUB_KEY_TYPE,
    "deposited_value" / DECIMAL,
    "borrowed_value" / DECIMAL,
    "allowed_borrow_value" / DECIMAL,
    "unhealthy_borrow_value" / DECIMAL,
    "padding" / U8[64],
    "deposits_len" / U8,
    "borrowed_len" / U8,
    # OBLIGATION_COLLATERAL_LEN + (
    # OBLIGATION_LIQUIDITY_LEN * (MAX_OBLIGATION_RESERVES - 1)
    # )
    "data_flat" / U8[88 + (112 * (10 - 1))],
)
