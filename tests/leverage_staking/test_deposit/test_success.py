from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from tests.leverage_staking.test_deposit.conftest import call_instruction


def test_success_deposit_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success deposit transaction
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account
    When
        - Send instruction deposit(1 SOL) from Source account to Target account
    Then
        - Transaction success return correct signature
    """
    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_deposit_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Source wallet has correct balance
    """
    client = Client(cfg.validator)

    pre_main_acc_balance = client.get_balance(source_account.public_key)["result"][
        "value"
    ]

    call_instruction(
        ref_keys=ref_keys,
        amount=1,
        source_account=source_account,
        target_account=target_account,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    post_main_acc_balance = client.get_balance(source_account.public_key)["result"][
        "value"
    ]

    assert float(pre_main_acc_balance) == float(post_main_acc_balance)


def test_success_deposit_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Target wallet has correct balance
    """
    client = Client(cfg.validator)

    pre_txt_sol_acc_balance = client.get_token_account_balance(
        target_account.public_key
    )["result"]["value"]["amount"]

    call_instruction(
        ref_keys=ref_keys,
        amount=1,
        source_account=source_account,
        target_account=target_account,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    post_txt_sol_acc_balance = client.get_token_account_balance(
        target_account.public_key
    )["result"]["value"]["amount"]

    assert float(post_txt_sol_acc_balance) == float(pre_txt_sol_acc_balance)
