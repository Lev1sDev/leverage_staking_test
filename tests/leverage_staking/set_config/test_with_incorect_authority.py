import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.utils import get_account_info
from tests.utils import is_rpc_error_found

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_set_config_fail_with_other_authority(
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
        main_test_account: Keypair,
        init_ls_state_for_feature: Keypair,
):
    """
    Set config with incorrect admin authority
    Given
        - Initialized Leveraged staking state account with
        - Default main test account(fee payer)
        - New admin_authority different from Init LS state account admin_authority
    When
        - Execute set config with new admin_authority
    Then
        - Transaction must be return RpcException
    """

    logger.info("Generate incorrect authority keypair")
    incorrect_admin_authority = Keypair.generate()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys.copy(),
            strategy_config=strategy_config.copy(),
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
            admin_authority=incorrect_admin_authority,
        )

    assert is_rpc_error_found(exc, "invalid authority key")


def test_check_strategy_config_data(
        strategy_config: entities.LeverageStakingConfigExternal,
        ref_keys: entities.ReferentialKeys,
        main_test_account: Keypair,
        init_ls_state_for_feature: Keypair,
):
    """
    Test strategy config after set config with incorreect admin_authority
    Given
        - Initialized Leveraged staking state account with
        - Default main test account(fee payer)
        - New admin_authority different from Init LS state account admin_authority
    When
        - Execute set config with new admin_authority
    Then
        - strategy config data in leveraged staking state account not changed
    """
    incorrect_admin_authority = Keypair.generate()

    config = strategy_config.copy()

    try:
        call_instruction(
            ref_keys=ref_keys.copy(),
            strategy_config=config,
            ls_state=init_ls_state_for_feature,
            main_test_account=main_test_account,
            admin_authority=incorrect_admin_authority,
        )
    except RPCException:
        pass

    actual_acc_info = get_account_info(
        init_ls_state_for_feature.public_key, LS_STATE_ACCOUNT_SCHEMA
    )

    actual_config = entities.LeverageStakingConfigExternal(
        min_ltv=actual_acc_info["min_ltv"],
        max_ltv=actual_acc_info["max_ltv"],
        profit_percent=actual_acc_info["profit_percent"],
        profit_calc_interval=actual_acc_info["profit_calc_interval"],
        max_pool_value=actual_acc_info["max_pool_value"],
        profit_wallet=PublicKey(actual_acc_info["profit_wallet"]),
    )

    assert actual_config == config
