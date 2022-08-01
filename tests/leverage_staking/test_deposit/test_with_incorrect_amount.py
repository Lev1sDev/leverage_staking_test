from typing import Union

import pytest
from construct import FormatFieldError
from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from tests.leverage_staking.test_deposit.call_instruction import call

LESS_MIN_AMOUNT = 0
MORE_MAX_AMOUNT = 100000000000001
NEGATIVE_AMOUNT = -1
FLOAT_AMOUNT = 0.1
STRING_AMOUNT = "1"


@pytest.mark.parametrize("amount", [LESS_MIN_AMOUNT, MORE_MAX_AMOUNT])
def test_fail_deposit_transaction(
    amount: int,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    """
    Test check fail transaction with incorrect amount
    @param amount:
    @param ref_keys:
    @param strategy_config:
    @param main_test_account:
    @param spl_txt_sol_account:
    """

    with pytest.raises(RPCException):
        call(
            ref_keys=ref_keys,
            amount=amount,
            main_test_account=main_test_account,
            spl_txt_sol_account=spl_txt_sol_account,
        )


@pytest.mark.parametrize("amount", [NEGATIVE_AMOUNT, FLOAT_AMOUNT, STRING_AMOUNT])
def test_fail_deposit_format_amount(
    amount: Union[int, float, str],
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    """
    Test check format field error with incorrect format amount
    @param amount:
    @param ref_keys:
    @param strategy_config:
    @param main_test_account:
    @param spl_txt_sol_account:
    """

    with pytest.raises(FormatFieldError):
        call(
            ref_keys=ref_keys,
            amount=amount,
            main_test_account=main_test_account,
            spl_txt_sol_account=spl_txt_sol_account,
        )


def test_fail_deposit_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    """
    Test check balance source wallet when transaction fail
    @param ref_keys:
    @param strategy_config:
    @param main_test_account:
    @param spl_txt_sol_account:
    """
    client = Client(cfg.validator)

    pre_main_acc_balance = client.get_balance(main_test_account.public_key)["result"][
        "value"
    ]

    try:
        call(
            ref_keys=ref_keys,
            amount=LESS_MIN_AMOUNT,
            main_test_account=main_test_account,
            spl_txt_sol_account=spl_txt_sol_account,
        )
    except RPCException:
        pass

    post_main_acc_balance = client.get_balance(main_test_account.public_key)["result"][
        "value"
    ]

    assert float(pre_main_acc_balance) == float(post_main_acc_balance)


def test_fail_deposit_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    """
    Test check balance target wallet when transaction fail
    @param ref_keys:
    @param strategy_config:
    @param main_test_account:
    @param spl_txt_sol_account:
    """
    client = Client(cfg.validator)

    pre_txt_sol_acc_balance = client.get_token_account_balance(
        spl_txt_sol_account.public_key
    )["result"]["value"]["amount"]

    try:
        call(
            ref_keys=ref_keys,
            amount=LESS_MIN_AMOUNT,
            main_test_account=main_test_account,
            spl_txt_sol_account=spl_txt_sol_account,
        )
    except RPCException:
        pass

    post_txt_sol_acc_balance = client.get_token_account_balance(
        spl_txt_sol_account.public_key
    )["result"]["value"]["amount"]

    assert float(post_txt_sol_acc_balance) == float(pre_txt_sol_acc_balance)
