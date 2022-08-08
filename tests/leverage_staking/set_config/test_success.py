import logging
import time
from typing import Union

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src.entities import (
    LeverageStakingConfigExternal,
    ReferentialKeys,
)
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import (
    get_account_info,
    prepare_rpc_exception,
)

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_success_transaction(
    ref_keys: ReferentialKeys,
    strategy_config: LeverageStakingConfigExternal,
    main_test_account: Keypair,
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
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
            admin_authority=main_test_account,
        )

    except RPCException as exc:
        assert False, prepare_rpc_exception(exc)


@pytest.mark.parametrize(
    "key,value",
    [
        ("min_ltv", 9999999999),
        ("max_ltv", 99999999999),
        ("profit_percent", 199999999),
        ("profit_calc_interval", 999),
        ("max_pool_value", 99999999999999),
        ("profit_wallet", PublicKey("PRFQ1B51pEcdiRuBmY2ej3ustmsUbznh8qiFfRUdKp6")),
    ],
)
def test_success_change_strategy_config(
    ref_keys: ReferentialKeys,
    strategy_config: LeverageStakingConfigExternal,
    main_test_account: Keypair,
    key: str,
    value: Union[int, PublicKey],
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
    setattr(strategy_config, key, value)

    call_instruction(
        strategy_config=strategy_config,
        ls_state=cfg.init_ls_state,
        fee_payer=main_test_account,
        admin_authority=main_test_account,
    )

    logger.info(f"Wait 20 seconds after transaction apply...")
    time.sleep(20)

    account_data = get_account_info(cfg.init_ls_state, LS_STATE_ACCOUNT_SCHEMA)

    assert account_data[key] == getattr(strategy_config, key)
