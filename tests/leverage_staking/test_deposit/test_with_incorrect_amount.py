import pytest
from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from tests.leverage_staking.test_deposit.conftest import call_instruction

LESS_MIN_AMOUNT = 0
MORE_MAX_AMOUNT = 100000000000001


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_transaction(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Deposit with incorrect amount
    Given
        - Initialized Leveraged staking state account
        - main test account (Source wallet)
        - Spl token account (Target wallet)
        - amount (SOL)
    When
        - Send instruction deposit with incorrect amount
    Then
        - Transaction must be return RpcException
    """

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )

    print(exc)


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_balance_source_wallet(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet after incorrect Deposit
    Given
        - Initialized Leveraged staking state account
        - main test account (Source wallet)
        - Spl token account (Target wallet)
        - amount (SOL)
    When
        - Send instruction deposit with incorrect amount
    Then
        - Source wallet has correct balance
    """
    client = Client(cfg.validator)

    pre_main_acc_balance = client.get_balance(source_account.public_key)["result"][
        "value"
    ]

    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException:
        pass

    post_main_acc_balance = client.get_balance(source_account.public_key)["result"][
        "value"
    ]

    assert float(pre_main_acc_balance) == float(post_main_acc_balance)


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_balance_target_wallet(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet after incorrect Deposit
    Given
        - Initialized Leveraged staking state account
        - main test account (Source wallet)
        - Spl token account (Target wallet)
        - amount (SOL)
    When
        - Send instruction deposit with incorrect amount
    Then
        - Target wallet has correct balance
    """
    client = Client(cfg.validator)

    pre_txt_sol_acc_balance = client.get_token_account_balance(
        target_account.public_key
    )["result"]["value"]["amount"]

    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException:
        pass

    post_txt_sol_acc_balance = client.get_token_account_balance(
        target_account.public_key
    )["result"]["value"]["amount"]

    assert float(post_txt_sol_acc_balance) == float(pre_txt_sol_acc_balance)
