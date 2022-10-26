import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src.helpers import Wallet, Account
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities, address,
)
from src.leverage_staking.layout import RESERVE_LAYOUT, LENDING_MARKET_LAYOUT


def call_deposit_instruction(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_wallet: Keypair,
    source_wallet: PublicKey,
    target_wallet: PublicKey,
    ls_state: Keypair,
):
    """
    Call instruction deposit
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(
            ls_state.public_key,
            ref_keys,
            main_test_wallet.public_key,
        )
        .deposit(
            ref_keys=ref_keys,
            amount=amount,
            ls_state=ls_state.public_key,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            user_transfer_authority=main_test_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result


def call_deposit_to_lido_instruction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction DepositToLido
    """
    result = (
        LeverageStakingExecutor()
            .deposit_to_lido(
            ls_state=ls_state.public_key,
            ref_keys=ref_keys,
        )
            .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result


def call_rebalance_and_compute_budget_instruction(
    trace_id: int,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction Rebalance and ComputeBudget
    """
    sol_reserve = Account(public_key=ref_keys.solend_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    sol_reserve_liquidity_supply = PublicKey(sol_reserve["liquidity"]["supply_pubkey"])
    switchboard_sol_price = PublicKey(
        sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    st_sol_reserve = Account(public_key=ref_keys.solend_st_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    st_sol_reserve_liquidity_supply = PublicKey(
        st_sol_reserve["liquidity"]["supply_pubkey"]
    )
    st_sol_reserve_collateral_supply = PublicKey(
        st_sol_reserve["collateral"]["supply_pubkey"]
    )
    switchboard_st_sol_price = PublicKey(
        st_sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    lending_market = Account(public_key=ref_keys.solend_lending_market).get_info(
        LENDING_MARKET_LAYOUT
    )
    bump_seed = lending_market["bump_seed"]

    result = (
        LeverageStakingExecutor()
            .compute_budget(
            ls_state=ls_state.public_key
        )
            .rebalance(
            ls_state=ls_state.public_key,
            ref_keys=ref_keys,
            admin_authority=main_test_wallet.public_key,
            solend_sol_supply=sol_reserve_liquidity_supply,
            solend_st_sol_supply=st_sol_reserve_liquidity_supply,
            solend_cst_sol_supply=st_sol_reserve_collateral_supply,
            solend_fee_receiver=main_test_wallet.public_key,
            switchboard_sol_price=switchboard_sol_price,
            switchboard_st_sol_price=switchboard_st_sol_price,
            bump_seed=bump_seed,
            trace_id=trace_id,
        )
            .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result
