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
from src.leverage_staking.layout import CONTRACT_LAYOUT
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
    # data = [0, 228, 122, 203, 49, 254, 215, 7, 43, 190, 78, 80, 167, 218, 122, 88, 90,
    #        217, 125, 52, 23, 253, 106, 108, 47, 30, 177, 219, 31, 228, 52, 134, 115,
    #        244, 117, 9, 189, 223, 88, 15, 68, 62, 82, 62, 72, 195, 251, 10, 142, 18,
    #        212, 101, 84, 251, 100, 87, 181, 112, 189, 174, 130, 58, 132, 180, 212, 192,
    #        121, 231, 209, 136, 146, 219, 12, 72, 225, 23, 171, 100, 115, 148, 73, 119,
    #        171, 250, 139, 27, 169, 188, 157, 120, 106, 109, 194, 37, 27, 231, 196, 6,
    #        133, 82, 7, 101, 90, 79, 76, 79, 182, 109, 230, 155, 132, 208, 139, 188, 85,
    #        254, 238, 252, 23, 129, 150, 10, 169, 252, 76, 81, 121, 126, 166, 6, 133, 82,
    #        7, 101, 90, 79, 76, 79, 182, 109, 230, 155, 132, 208, 139, 188, 85, 254, 238,
    #        252, 23, 129, 150, 10, 169, 252, 76, 81, 121, 126, 166, 5, 12, 165, 62, 57,
    #        150, 209, 148, 243, 139, 99, 241, 76, 22, 34, 57, 240, 95, 250, 40, 108, 182,
    #        67, 13, 184, 111, 2, 217, 183, 23, 160, 162, 108, 224, 131, 18, 160, 38, 105,
    #        93, 199, 122, 171, 241, 183, 4, 170, 33, 3, 239, 1, 193, 152, 8, 171, 199,
    #        182, 55, 146, 96, 100, 48, 3, 85, 160, 123, 14, 210, 47, 122, 156, 72, 180,
    #        97, 47, 112, 157, 247, 128, 156, 223, 227, 181, 203, 244, 80, 69, 66, 42, 40,
    #        202, 193, 253, 239, 92, 173, 5, 190, 50, 2, 56, 16, 88, 241, 242, 222, 235,
    #        53, 120, 79, 51, 12, 158, 226, 40, 220, 104, 236, 250, 57, 190, 136, 33, 28,
    #        147, 9, 66, 3, 0, 70, 195, 35, 0, 0, 0, 0, 0, 39, 185, 41, 0, 0, 0, 0, 0, 8,
    #        175, 47, 0, 0, 0, 0, 0, 45, 49, 1, 0, 0, 0, 0, 10, 0, 0, 0, 0, 0, 0, 0, 0,
    #        101, 205, 29, 0, 0, 0, 0, 0, 101, 205, 29, 0, 0, 0, 0, 0, 232, 118, 72, 23,
    #        0, 0, 0]
    # parsing_data = CONTRACT_LAYOUT.parse(bytearray(data))
    actual_acc_info = Account(public_key=PublicKey("HQpCoDHWUtqmQ5hF2s6KpYPLRUhEoAappJLoHq4Tv97K")).get_info(
        LS_STATE_ACCOUNT_SCHEMA
    )
    info = actual_acc_info["solend_id"]
    logger.info(PublicKey(info))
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
