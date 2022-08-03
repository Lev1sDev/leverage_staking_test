import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from src.leverage_staking.layout import LS_STATE_ACCOUNT_LAYOUT
from src.utils import get_account_info
from .conftest import call_instruction


def test_set_config_fail_with_other_authority(
        strategy_config: entities.LeverageStakingConfigExternal,
        ref_keys: entities.ReferentialKeys,
        main_test_account: Keypair
):
    incorrect_admin_authority = Keypair()

    with pytest.raises(RPCException):
        call_instruction(
            strategy_config=strategy_config,
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
            admin_authority=incorrect_admin_authority,
        )


def test_check_strategy_config_data(
        strategy_config: entities.LeverageStakingConfigExternal,
        ref_keys: entities.ReferentialKeys,
        main_test_account: Keypair
):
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
    actual_config = strategy_config.from_parsed_struct(info['config'])

    assert actual_config == strategy_config
