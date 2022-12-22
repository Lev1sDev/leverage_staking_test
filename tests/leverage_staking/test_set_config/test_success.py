import logging
from typing import Union

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src.entities import LeverageStakingConfigExternal
from src.helpers import Account
from src.leverage_staking.layout import LS_STATE_LAYOUT
from src.utils import prepare_rpc_exception

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_success_transaction(
    strategy_config: LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Set config transaction success sent
    Given
        - Initialized Leveraged staking state account
        - Default main test account(fee payer)
    When
        - Execute set config with correct strategy config params
    Then
        - Transaction success return correct signature
    """
    try:
        call_instruction(
            strategy_config=strategy_config,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
            admin_authority=main_test_wallet,
        )
    except RPCException as exc:
        assert False, prepare_rpc_exception(exc)


@pytest.mark.parametrize(
    "key,value,get_lamports",
    [
        ("ltv_low", 599999999, True),
        ("ltv_high", 699999999, True),
        ("ltv_max", 799999999, True),
        ("profit_percent", 19999999, True),
        ("deposit_fee", 19999999, True),
        ("profit_calc_interval", 9, False),
        ("swap_max_price_impact", 499999999, True),
        ("gas_refill_max_rate", 499999999, True),
        ("max_pool_value", 99999999999, False),
        ("max_pool_value", 99999999999, False),
        ("csol_safety_factor", 1, True),
        ("max_withdraw", 500000000, False),
    ],
)
def test_success_change_strategy_config(
    strategy_config: LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
    key: str,
    value: Union[int, PublicKey],
    get_lamports: bool,
):
    """
    Check (parametrize strategy config params)
    Given
        - Initialized Leveraged staking state account
        - Default main test account(fee payer)
    When
        - Execute set config with correct strategy config param
    Then
        - Current value changed in leveraged staking state account
    """
    logger.info(f"Check strategy config key {key}, value - {value}")

    config = strategy_config.copy()

    setattr(config, key, value)

    result = call_instruction(
        strategy_config=config,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
        admin_authority=main_test_wallet,
    )

    account_data = Account(public_key=result["ls_state"].public_key).get_info(
        LS_STATE_LAYOUT
    )
    account_value = account_data[key] / (10**9) if get_lamports else account_data[key]

    assert account_value == value
