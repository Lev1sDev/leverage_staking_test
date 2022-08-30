import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException
from solana.utils.helpers import decode_byte_string

from config import cfg
from src import entities
from src.leverage_staking.layout import SPL_TOKEN_ACCOUNT_LAYOUT
from tests.leverage_staking.test_deposit.conftest import call_instruction
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)

LESS_MIN_AMOUNT = 0
MORE_MAX_AMOUNT = 100000000000001


@pytest.mark.parametrize(
    "amount,error",
    [
        (LESS_MIN_AMOUNT, "too small deposit"),
        (MORE_MAX_AMOUNT, "strategy's pool value limit reached"),
    ],
)
def test_fail_deposit_transaction(
    amount: int,
    error: str,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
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

    logger.info(f"Check with amount {amount}")

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_wallet=simple_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, error)


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_balance_source_wallet(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet after incorrect Deposit
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account (Fee payer)
        - amount (SOL)
    When
        - Get source wallet balance before Deposit instruction
        - Send instruction deposit with incorrect amount
        - Get source walletbalance after Deposit instruction
    Then
        - Source wallet balance deposit before and after equals
    """
    logger.info(f"Check with amount {amount}")

    client = Client(cfg.validator)

    pre_main_acc_balance = client.get_balance(simple_wallet.public_key)["result"][
        "value"
    ]

    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_wallet=simple_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException:
        pass

    post_main_acc_balance = client.get_balance(simple_wallet.public_key)["result"][
        "value"
    ]

    assert float(pre_main_acc_balance) == float(post_main_acc_balance)


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_balance_target_wallet(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet after incorrect Deposit
    Given
       - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account (Fee payer)
        - amount (SOL)
    When
        - Get target wallet balance before Deposit instruction
        - Send instruction deposit with incorrect amount
        - Get target wallet balance after Deposit instruction
    Then
        - Target wallet balance deposit before and after equals
    """
    client = Client(cfg.validator)

    resp = client.get_account_info(txt_sol_spl_token_wallet.public_key)
    pre_txt_sol_acc_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=amount,
            source_wallet=simple_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException:
        pass

    resp = client.get_account_info(txt_sol_spl_token_wallet.public_key)
    post_txt_sol_acc_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    assert float(post_txt_sol_acc_balance) == float(pre_txt_sol_acc_balance)
