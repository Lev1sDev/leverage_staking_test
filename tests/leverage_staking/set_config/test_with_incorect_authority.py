import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from src.leverage_staking.account_schemas import LS_STATE_ACCOUNT_SCHEMA
from src.leverage_staking.utils import create_ls_state_account
from src.utils import get_account_info
from tests.utils import is_rpc_error_found

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_set_config_fail_with_other_authority(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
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
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            main_test_account=main_test_account,
            admin_authority=incorrect_admin_authority,
        )

    assert is_rpc_error_found(exc, "invalid authority key")


def test_check_strategy_config_data(
    strategy_config: entities.LeverageStakingConfigExternal,
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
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

    ls_state = create_ls_state_account(main_test_account)

    try:
        call_instruction(
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            ls_state=ls_state,
            main_test_account=main_test_account,
            admin_authority=incorrect_admin_authority,
        )
    except RPCException:
        pass

    prev_account_info = get_account_info(cfg.init_ls_state, LS_STATE_ACCOUNT_SCHEMA)

    actual_config = entities.LeverageStakingConfigExternal(
        min_ltv=prev_account_info["min_ltv"],
        max_ltv=prev_account_info["max_ltv"],
        profit_percent=prev_account_info["profit_percent"],
        profit_calc_interval=prev_account_info["profit_calc_interval"],
        max_pool_value=prev_account_info["max_pool_value"],
        profit_wallet=PublicKey(prev_account_info["profit_wallet"]),
    )

    assert actual_config == strategy_config
