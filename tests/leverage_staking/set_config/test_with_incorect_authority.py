import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from src.leverage_staking.layout import LS_STATE_ACCOUNT_LAYOUT
from src.utils import get_account_info

from ...utils import is_rpc_error_found
from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_set_config_fail_with_other_authority(
    strategy_config: entities.LeverageStakingConfigExternal,
    ref_keys: entities.ReferentialKeys,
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
    incorrect_admin_authority = Keypair()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            strategy_config=strategy_config,
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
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
    incorrect_admin_authority = Keypair()

    try:
        call_instruction(
            strategy_config=strategy_config,
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
            admin_authority=incorrect_admin_authority,
        )
    except RPCException:
        pass

    info = get_account_info(cfg.init_ls_state, LS_STATE_ACCOUNT_LAYOUT)
    actual_config = strategy_config.from_parsed_struct(info["config"])

    assert actual_config == strategy_config
