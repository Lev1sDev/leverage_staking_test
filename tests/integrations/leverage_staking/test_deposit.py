import logging
import time

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from src.helpers import Account, Solend
from src.leverage_staking import address
from src.leverage_staking.layout import (
    SPL_TOKEN_ACCOUNT_LAYOUT, LS_STATE_LAYOUT, OBLIGATION_LAYOUT, RESERVE_LAYOUT,
    REBALANCE_STATE_LAYOUT
)
from tests.integrations.leverage_staking.conftest import (
    call_deposit_instruction,
    call_rebalance_and_compute_budget_instruction,
    call_deposit_to_lido_instruction
)
from tests.utils import check_rebalance_state_status

logger = logging.getLogger(__name__)


def test_success_deposit_transaction(
        ref_keys: entities.ReferentialKeys,
        main_test_wallet: Keypair,
        txt_sol_spl_token_wallet: PublicKey,
        sol_spl_token_wallet: PublicKey,
        init_ls_state_for_feature: Keypair,
        ls_initialized_token_pair: PublicKey,
):
    """
    Check success deposit transaction
    Given
        - Initialized Leveraged staking state account
        - Source wallet (Sol wallet)
        - Target wallet (txt_sol_spl_token_wallet)
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Transaction success return correct signature
    """
    ls_state = Account(init_ls_state_for_feature.public_key).get_info(LS_STATE_LAYOUT)
    deposit_fee = ls_state["deposit_fee"] / (10 ** 18)

    prev_source_acc_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    prev_txt_sol_acc_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    st_sol_reserve = Account(ref_keys.solend_st_sol_reserve).get_info(RESERVE_LAYOUT)
    st_sol_liquidity_oracle = PublicKey(st_sol_reserve["liquidity"]["pyth_oracle_pubkey"])
    st_sol_liquidity_switchboard_oracle = PublicKey(st_sol_reserve["liquidity"]["switchboard_oracle_pubkey"])

    sol_reserve = Account(ref_keys.solend_sol_reserve).get_info(RESERVE_LAYOUT)
    sol_liquidity_oracle = PublicKey(sol_reserve["liquidity"]["pyth_oracle_pubkey"])
    sol_liquidity_switchboard_oracle = PublicKey(sol_reserve["liquidity"]["switchboard_oracle_pubkey"])

    obligation = address.find_obligation(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )

    Solend(cfg.solend_program.public_key).refresh_reserve(
        fee_payer=main_test_wallet,
        reserve=ref_keys.solend_st_sol_reserve,
        reserve_liquidity_oracle=st_sol_liquidity_oracle,
        reserve_liquidity_switchboard_oracle=st_sol_liquidity_switchboard_oracle
    )
    Solend(cfg.solend_program.public_key).refresh_reserve(
        fee_payer=main_test_wallet,
        reserve=ref_keys.solend_sol_reserve,
        reserve_liquidity_oracle=sol_liquidity_oracle,
        reserve_liquidity_switchboard_oracle=sol_liquidity_switchboard_oracle
    )
    Solend(cfg.solend_program.public_key).refresh_obligation(
        fee_payer=main_test_wallet,
        obligation=obligation,
    )
    amount = 1000000000
    call_deposit_instruction(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    assert check_rebalance_state_status(init_ls_state_for_feature.public_key, "Initial")

    call_deposit_to_lido_instruction(
        ref_keys=ref_keys,
        ls_state=init_ls_state_for_feature,
        main_test_wallet=main_test_wallet
    )

    assert check_rebalance_state_status(
        init_ls_state_for_feature.public_key, "NeedSolendDeposit"
    )

    call_rebalance_and_compute_budget_instruction(
        trace_id=0,
        ref_keys=ref_keys,
        ls_state=init_ls_state_for_feature,
        main_test_wallet=main_test_wallet
    )

    assert check_rebalance_state_status(
        init_ls_state_for_feature.public_key, "Active"
    )

    logger.info("1st Leverage increase cycle")
    call_rebalance_and_compute_budget_instruction(
        trace_id=1,
        ref_keys=ref_keys,
        ls_state=init_ls_state_for_feature,
        main_test_wallet=main_test_wallet
    )
    assert check_rebalance_state_status(
        init_ls_state_for_feature.public_key, "NeedLidoDeposit"
    )

    call_deposit_to_lido_instruction(
        ref_keys=ref_keys,
        ls_state=init_ls_state_for_feature,
        main_test_wallet=main_test_wallet
    )
    assert check_rebalance_state_status(
        init_ls_state_for_feature.public_key, "NeedSolendDeposit"
    )

    call_rebalance_and_compute_budget_instruction(
        trace_id=2,
        ref_keys=ref_keys,
        ls_state=init_ls_state_for_feature,
        main_test_wallet=main_test_wallet
    )
    assert check_rebalance_state_status(
        init_ls_state_for_feature.public_key, "Active"
    )

    ls_state = Account(init_ls_state_for_feature.public_key).get_info(LS_STATE_LAYOUT)
    exchange_rate = ls_state["exchange_rate"]
    ltv_high = ls_state["ltv_high"] / (10 ** 9)
    ltv_low = ls_state["ltv_low"] / (10 ** 9)

    obligation_info = Account(obligation).get_info(
        OBLIGATION_LAYOUT)
    borrow = obligation_info["borrowed_value"]
    loan = obligation_info["deposited_value"]

    txt_sol_price = exchange_rate["pool_value"] / exchange_rate["txt_sol_supply"]
    post_source_acc_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    post_txt_sol_acc_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    logger.info("Check txtSOL price changing")
    assert txt_sol_price > 0, "txtSOL price unchanging"

    logger.info("Check SOL amount")
    assert (
        abs((prev_source_acc_balance - post_source_acc_balance) - amount) < 10**9
    )

    logger.info("Check txtSOL amount")
    assert (
        abs((post_txt_sol_acc_balance - prev_txt_sol_acc_balance)
            - amount * (1 - deposit_fee) / txt_sol_price) < 10 ** 3
        and (post_txt_sol_acc_balance - prev_txt_sol_acc_balance) > 0
    )

    logger.info("Check LTV health")
    assert ltv_high > (borrow / loan) > ltv_low
