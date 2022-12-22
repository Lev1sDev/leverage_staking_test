import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Account
from src.leverage_staking.layout import SPL_TOKEN_ACCOUNT_LAYOUT
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit,
)
from tests.leverage_staking.test_setup_withdraw.conftest import (
    call_instruction as call_setup_withdraw,
)

logger = logging.getLogger(__name__)


def test_success_setup_withdraw_transaction(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check success SetupWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account
    When
        - Send instruction deposit 100 SOL lamports
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 99 lsmports (amount - fee)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Transaction success return correct signature
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL lamports")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    logger.info(f"Setup withdraw {source_balance} txtSOL lamports")

    try:
        call_setup_withdraw(
            ref_keys=ref_keys,
            amount=source_balance,
            source_wallet=txt_sol_spl_token_wallet,
            target_wallet=sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_setup_withdraw_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check source wallet balance after SetupWithdraw instruction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL wallet
        - main test account
    When
        - Send instruction deposit 100 SOL lamports
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 99 lamports (amount - fee)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Source wallet has correct balance
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL lamports")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    pre_source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    logger.info(f"Setup withdraw {pre_source_balance} txtSOL lamports")
    call_setup_withdraw(
        ref_keys=ref_keys,
        amount=pre_source_balance,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    assert float(pre_source_balance) > float(post_source_balance)


def test_success_setup_withdraw_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check target wallet balance after SetupWithdraw instruction
    Given
        - Initialized Leveraged staking state account
        - Simple wallet (Sol wallet)
        - Txt SOL spl token wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit 100 SOL lamports
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 99 lamports (amount - fee)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Target wallet has correct balance
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL lamports")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    pre_target_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    logger.info(f"Setup withdraw {source_balance} txtSOL lamports")
    call_setup_withdraw(
        ref_keys=ref_keys,
        amount=source_balance,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_target_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    assert float(pre_target_balance) == float(post_target_balance)
