import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey

from src import (
    entities,
)
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import get_account_info
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit,
)

logger = logging.getLogger(__name__)


def test_correct_update_exchange_rate(
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
    ref_keys: entities.ReferentialKeys,
    source_wallet: Keypair,
    target_wallet: Keypair,
    sol_wallet: PublicKey,
):
    """
    Update exchange rate
    Given
        - Initialized Leveraged staking state account
        - Target wallet
        - Main test wallet (Fee payer)
    When
        - Create sol wallet address (PDA) and airdrop 100 lamports
        - Mint to target wallet 100 txt lamports
        - Send instruction UpdateExchangeRate
    Then
        - Get leverage staking state account info
        and check exchange rate txt_sol_supply / pool_value = 0.5
    """
    deposit_amount = 100

    logger.info(
        f"Send instruction Deposit to mint"
        f" to target wallet {deposit_amount} txt lamports"
    )

    call_deposit(
        ref_keys=ref_keys,
        amount=deposit_amount,
        main_test_account=main_test_account,
        source_account=source_wallet,
        target_account=target_wallet,
        ls_state=init_ls_state_for_feature,
    )

    (
        LeverageStakingExecutor()
        .update_exchange_rate(init_ls_state_for_feature.public_key, ref_keys)
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[main_test_account],
        )
    )

    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 0.5")
    account_data = get_account_info(
        init_ls_state_for_feature.public_key, LS_STATE_ACCOUNT_SCHEMA
    )
    assert account_data["txt_sol_supply"] / account_data["pool_value"] == 0.5


def test_correct_update_exchange_rate_after_deposit(
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
    source_wallet: Keypair,
    target_wallet: Keypair,
    sol_wallet: PublicKey,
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
        and check exchange rate txt_sol_supply / pool_value = 0.5
    """
    deposit_amount = 100

    logger.info(
        f"Send instruction Deposit to mint"
        f" to target wallet {deposit_amount} txt lamports"
    )

    call_deposit(
        ref_keys=ref_keys,
        amount=deposit_amount,
        main_test_account=main_test_account,
        source_account=source_wallet,
        target_account=target_wallet,
        ls_state=init_ls_state_for_feature,
    )

    logger.info(f"Send instruction Deposit with amount = {deposit_amount}")

    call_deposit(
        ref_keys=ref_keys,
        amount=deposit_amount,
        main_test_account=main_test_account,
        source_account=source_wallet,
        target_account=target_wallet,
        ls_state=init_ls_state_for_feature,
    )

    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 0.5")
    account_data = get_account_info(
        init_ls_state_for_feature.public_key, LS_STATE_ACCOUNT_SCHEMA
    )
    assert account_data["txt_sol_supply"] / account_data["pool_value"] == 0.5
