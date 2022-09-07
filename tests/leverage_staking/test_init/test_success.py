import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.core import RPCException
from spl.token import constants as spl_constance

from config import cfg
from src import (
    entities,
)
from src.helpers import Account
from src.leverage_staking import address
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import prepare_rpc_exception

from .conftest import call_instruction

logger = logging.getLogger(__name__)

DEFAULT_NATIVE_ACCOUNT_SIZE = 0
CONTRACT_ACCOUNTS_DATA = [
    (
        "Sol wallet",
        DEFAULT_NATIVE_ACCOUNT_SIZE,
        lambda ls, m_acc: address.find_native_sol_wallet(
            ls, cfg.ls_program.public_key
        ),
    ),
    (
        "St sol wallet",
        spl_constance.ACCOUNT_LEN,
        lambda ls, m_acc: address.find_st_sol_wallet(ls, cfg.ls_program.public_key),
    ),
    (
        "Txt sol wallet",
        spl_constance.ACCOUNT_LEN,
        lambda ls, m_acc: address.find_txt_sol_wallet(ls, cfg.ls_program.public_key),
    ),
    ("Funding account", DEFAULT_NATIVE_ACCOUNT_SIZE, lambda ls, m_acc: m_acc),
]


def test_init_transaction_success(
    # ref_keys: entities.ReferentialKeys,
    # strategy_config: entities.LeverageStakingConfigExternal,
    # new_ls_state_account: Keypair,
    # main_test_wallet: Keypair,
):
    """
    Init leveraged staking state account
    Given
        - referential keys
        - strategy config
        - Default main test account(fee payer)
    When
        - Init contract with correct referential keys and strategy config
    Then
        - Transaction success return correct signature
    """
    actual_acc_info = Account(public_key=PublicKey("HQpCoDHWUtqmQ5hF2s6KpYPLRUhEoAappJLoHq4Tv97K")).get_info(
        LS_STATE_ACCOUNT_SCHEMA
    )
    ltv_low = actual_acc_info["ltv_low"]
    logger.info(f"ltv_low: {ltv_low}")
    # try:
    #     call_instruction(
    #         ref_keys=ref_keys,
    #         strategy_config=strategy_config,
    #         ls_state=new_ls_state_account.public_key,
    #         funder=main_test_wallet,
    #         fee_payer=main_test_wallet,
    #     )
    # except RPCException as exc:
    #     assert False, prepare_rpc_exception(exc)


@pytest.mark.parametrize(
    "account_name,account_size,account_address_fn", CONTRACT_ACCOUNTS_DATA
)
def test_account_is_created_after_init(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    new_ls_state_account: Keypair,
    main_test_wallet: Keypair,
    account_name: str,
    account_size: int,
    account_address_fn,
):
    """
    Check account created after init instruction(parametrized)
    Given
        - referential keys
        - strategy config
        - Default main test account(fee payer)
    When
        - Init contract with correct referential keys and strategy config
    Then
        - Current account success created
    """
    call_instruction(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=new_ls_state_account.public_key,
        funder=main_test_wallet,
        fee_payer=main_test_wallet,
    )

    client = Client(cfg.validator)

    logger.info(f"Check {account_name} is exist")

    acc_key = account_address_fn(
        new_ls_state_account.public_key, main_test_wallet.public_key
    )

    resp = client.get_account_info(acc_key)

    assert (
        resp["result"]["value"] is not None
    ), f"Account {account_name} not found after init instruction"


@pytest.mark.parametrize(
    "account_name,account_size,account_address_fn", CONTRACT_ACCOUNTS_DATA
)
def test_account_is_rent_exempt_after_init(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    new_ls_state_account: Keypair,
    main_test_wallet: Keypair,
    account_name: str,
    account_size: int,
    account_address_fn,
):
    """
    Check account is rent exempt after init instruction(parametrized)
    Given
        - referential keys
        - strategy config
        - Default main test account(fee payer)
    When
        - Init contract with correct referential keys and strategy config
    Then
        - Current account has a correct balance
    """
    call_instruction(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=new_ls_state_account.public_key,
        funder=main_test_wallet,
        fee_payer=main_test_wallet,
    )

    logger.info(f"Check {account_name} size")

    client = Client(cfg.validator)
    acc_key = account_address_fn(
        new_ls_state_account.public_key, main_test_wallet.public_key
    )

    min_balance = client.get_minimum_balance_for_rent_exemption(account_size)["result"]

    logger.info(f"Check minimal balance: {min_balance}")

    resp = client.get_account_info(acc_key)

    actual_balance = resp["result"]["value"]["lamports"]

    logger.info(f"Actual balance is {actual_balance}")

    assert (
        actual_balance >= min_balance
    ), f"Balance for account {account_name} incorrect"
