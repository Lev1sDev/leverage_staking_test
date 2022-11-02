from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Account
from src.leverage_staking.layout import SPL_TOKEN_ACCOUNT_LAYOUT
from tests.leverage_staking.test_deposit.conftest import call_instruction


def test_success_deposit_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    txt_sol_spl_token_wallet: PublicKey,
    sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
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
    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            source_wallet=sol_spl_token_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_deposit_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check source wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source wallet
        - Target wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Source wallet has correct balance
    """
    pre_source_acc_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    call_instruction(
        ref_keys=ref_keys,
        amount=100,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_source_acc_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    assert float(pre_source_acc_balance) > float(post_source_acc_balance)


def test_success_deposit_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check target wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source wallet
        - Target wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Target wallet has correct balance
    """
    pre_txt_sol_acc_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    call_instruction(
        ref_keys=ref_keys,
        amount=100,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_txt_sol_acc_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    assert float(post_txt_sol_acc_balance) > float(pre_txt_sol_acc_balance)
