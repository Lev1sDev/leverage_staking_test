import logging

from solana.keypair import Keypair

from src import (
    entities,
    utils,
)
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import get_account_info

logger = logging.getLogger(__name__)


def test_correct_update_exchange_rate(
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
    ref_keys: entities.ReferentialKeys,
):
    """
    Update exchange rate
    Given
        - Initialized Leveraged staking state account
        - Target wallet
        - Main test wallet (Fee payer)
    When
        - Mint to target wallet 100 txt lamports
        - Create sol wallet address (PDA) and airdrop 50 lamports
        - Send instruction UpdateExchangeRate
    Then
        - Get leverage staking state account info
        and check exchange rate txt_sol_supply / pool_value = 2
    """

    (
        LeverageStakingExecutor()
        .update_exchange_rate(init_ls_state_for_feature.public_key, ref_keys)
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[main_test_account],
        )
    )

    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 2")
    account_data = get_account_info(
        init_ls_state_for_feature.public_key, LS_STATE_ACCOUNT_SCHEMA
    )
    assert account_data["txt_sol_supply"] / account_data["pool_value"] == 2


def test_correct_update_exchange_rate_after_deposit(
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
    target_wallet: Keypair,
    ref_keys: entities.ReferentialKeys,
):
    """
    Deposit operation does not change exchange rate
    Given
        - Initialized Leveraged staking state account
        - Target wallet
        - Main test account (Fee payer)
    When
        - Send instruction Deposit with amount = 100 lamports
    Then
        - Get leverage staking state account info
        and check exchange rate txt_sol_supply / pool_value = 2
    """
    source_wallet = utils.air_drop_for_account(20)

    deposit_amount = 100
    logger.info(f"Send instruction Deposit with amount = {deposit_amount}")
    (
        LeverageStakingExecutor()
        .update_exchange_rate(init_ls_state_for_feature.public_key, ref_keys)
        .deposit(
            deposit_amount,
            ls_state=init_ls_state_for_feature.public_key,
            source_wallet=source_wallet.public_key,
            target_wallet=target_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[source_wallet, main_test_account],
        )
    )
    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 2")
    account_data = get_account_info(
        init_ls_state_for_feature.public_key, LS_STATE_ACCOUNT_SCHEMA
    )
    assert account_data["txt_sol_supply"] / account_data["pool_value"] == 2
