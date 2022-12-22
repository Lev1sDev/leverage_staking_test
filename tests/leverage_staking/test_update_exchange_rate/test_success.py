import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src import entities
from src.helpers import (
    Account,
    Wallet,
)
from src.leverage_staking import (
    LeverageStakingExecutor,
    address,
)
from src.leverage_staking.layout import LS_STATE_LAYOUT
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit,
)

logger = logging.getLogger(__name__)


@pytest.mark.parametrize("amount", [100, 200, 1000])
def test_correct_update_exchange_rate(
    main_test_wallet: Keypair,
    init_ls_state_for_uxr: Keypair,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_for_uxr: PublicKey,
    amount: int,
    session_initialized_token_pair: PublicKey,
):
    """
    Update exchange rate
    Given
        - Initialized Leveraged staking state account
        - Source wallet (Sol wallet)
        - Target wallet (txt_sol_spl_token_wallet)
        - Main test wallet (Fee payer)
    When
        - Create sol wallet address (PDA) and airdrop lamports
        - Mint to target wallet txt lamports
        - Send instruction UpdateExchangeRate
    Then
        - Get leverage staking state account info
        and check exchange rate txt_sol_supply / pool_value = 0.5
    """
    fee = int(amount * (strategy_config.deposit_fee / (10**9)))

    logger.info(f"Create sol wallet address (PDA) and airdrop {amount - fee} lamports")

    native_sol_wallet = address.find_native_sol_wallet(
        init_ls_state_for_uxr.public_key, cfg.ls_program.public_key
    )
    Wallet(public_key=native_sol_wallet).air_drop_lamports(amount - fee)

    logger.info(
        f"Send instruction Deposit to mint to target wallet {amount} txt lamports"
    )

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        main_test_wallet=main_test_wallet,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_for_uxr,
        ls_state=init_ls_state_for_uxr,
    )

    (
        LeverageStakingExecutor()
        .update_exchange_rate(
            init_ls_state_for_uxr.public_key, ref_keys, main_test_wallet.public_key
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )

    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 0.5")
    account_data = Account(keypair=init_ls_state_for_uxr).get_info(LS_STATE_LAYOUT)[
        "exchange_rate"
    ]
    assert account_data["txt_sol_supply"] / account_data["pool_value"] == 0.5


@pytest.mark.parametrize("amount", [200, 400, 1000])
def test_correct_update_exchange_rate_after_deposit(
    main_test_wallet: Keypair,
    init_ls_state_for_uxr: Keypair,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_for_uxr: PublicKey,
    amount: int,
    session_initialized_token_pair: PublicKey,
):
    """
    Deposit operation does not change exchange rate
    Given
        - Initialized Leveraged staking state account
        - Source wallet (Sol wallet)
        - Target wallet (txt_sol_spl_token_wallet)
        - Main test wallet (Fee payer)
    When
        - Create sol wallet address (PDA) and airdrop lamports
        - Mint to target wallet txt lamports
        - Send instruction Deposit
    Then
        - Get leverage staking state account info
        and check exchange rate txt_sol_supply / pool_value = 0.5
    """
    fee = int(amount * (strategy_config.deposit_fee / (10**9)))

    logger.info(f"Create sol wallet address (PDA) and airdrop {amount - fee} lamports")

    native_sol_wallet = address.find_native_sol_wallet(
        init_ls_state_for_uxr.public_key, cfg.ls_program.public_key
    )
    Wallet(public_key=native_sol_wallet).air_drop_lamports(amount - fee)

    logger.info(
        f"Send instruction Deposit to mint to target wallet {amount} txt lamports"
    )

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        main_test_wallet=main_test_wallet,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_for_uxr,
        ls_state=init_ls_state_for_uxr,
    )

    logger.info(f"Send instruction Deposit with amount = {amount}")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        main_test_wallet=main_test_wallet,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_for_uxr,
        ls_state=init_ls_state_for_uxr,
    )

    logger.info(f"Check exchange rate txt_sol_supply / pool_value = 0.5")
    account_data = Account(keypair=init_ls_state_for_uxr).get_info(LS_STATE_LAYOUT)[
        "exchange_rate"
    ]

    ex_rate = round(account_data["txt_sol_supply"] / account_data["pool_value"], 2)
    assert ex_rate == 0.5
