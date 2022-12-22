import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Account
from src.leverage_staking.layout import LS_STATE_LAYOUT
from tests.utils import is_rpc_error_found

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_set_config_fail_with_other_authority(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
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
            strategy_config=strategy_config.copy(),
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
            admin_authority=incorrect_admin_authority,
        )

    assert is_rpc_error_found(exc, "invalid authority key")


def test_check_strategy_config_data(
    strategy_config: entities.LeverageStakingConfigExternal,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Test strategy config after set config with incorrect admin_authority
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
            strategy_config=config,
            ls_state=init_ls_state_for_feature,
            main_test_wallet=main_test_wallet,
            admin_authority=incorrect_admin_authority,
        )
    except RPCException:
        pass

    actual_acc_info = Account(public_key=init_ls_state_for_feature.public_key).get_info(
        LS_STATE_LAYOUT
    )

    actual_config = entities.LeverageStakingConfigExternal(
        ltv_low=actual_acc_info["ltv_low"] // (10**9),
        ltv_high=actual_acc_info["ltv_high"] // (10**9),
        ltv_max=actual_acc_info["ltv_max"] // (10**9),
        profit_percent=actual_acc_info["profit_percent"] // (10**9),
        deposit_fee=actual_acc_info["deposit_fee"] // (10**9),
        profit_calc_interval=actual_acc_info["profit_calc_interval"],
        swap_max_price_impact=actual_acc_info["swap_max_price_impact"] // (10**9),
        gas_refill_max_rate=actual_acc_info["gas_refill_max_rate"] // (10**9),
        max_pool_value=actual_acc_info["max_pool_value"],
        csol_safety_factor=actual_acc_info["csol_safety_factor"],
        max_withdraw=actual_acc_info["max_withdraw"],
<<<<<<< HEAD
=======
        rewards_apr=actual_acc_info["rewards_apr"],
        manual_preferred_stsol_price=actual_acc_info["manual_preferred_stsol_price"],
>>>>>>> draft
    )

    assert actual_config == config
