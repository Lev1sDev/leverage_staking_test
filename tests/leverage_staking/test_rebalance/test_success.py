from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Account
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.layout import (
    LENDING_MARKET_LAYOUT,
    RESERVE_LAYOUT,
)


def test_success_rebalance_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success rebalance transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
    When
        - Send instruction Rebalance
    Then
        - Transaction success return correct signature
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

    try:
        (
            LeverageStakingExecutor().rebalance(
                ls_state=init_ls_state_for_feature.public_key,
                ref_keys=ref_keys,
                admin_authority=main_test_wallet.public_key,
                solend_sol_supply=sol_reserve_liquidity_supply,
                solend_st_sol_supply=st_sol_reserve_liquidity_supply,
                solend_cst_sol_supply=st_sol_reserve_collateral_supply,
                solend_fee_receiver=main_test_wallet.public_key,
                switchboard_sol_price=switchboard_sol_price,
                switchboard_st_sol_price=switchboard_st_sol_price,
                bump_seed=bump_seed,
                trace_id=100,
            )
        )
    except RPCException as exc:
        assert False, exc
