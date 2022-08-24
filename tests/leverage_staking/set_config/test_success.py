import logging
from typing import Union

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src.entities import (
    LeverageStakingConfigExternal,
    ReferentialKeys,
)
from src.helpers import Account
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import prepare_rpc_exception

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_success_transaction(
    ref_keys: ReferentialKeys,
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
            ref_keys=ref_keys.copy(),
            strategy_config=strategy_config.copy(),
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
            admin_authority=main_test_wallet,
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
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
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

    config = strategy_config.copy()
    setattr(config, key, value)

    result = call_instruction(
        ref_keys=ref_keys.copy(),
        strategy_config=config,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
        admin_authority=main_test_wallet,
    )

    account_data = Account(public_key=result["ls_state"].public_key).get_info(
        LS_STATE_ACCOUNT_SCHEMA
    )

    assert account_data[key] == value
