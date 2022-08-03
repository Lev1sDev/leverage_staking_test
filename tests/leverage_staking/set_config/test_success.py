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
from src.leverage_staking.layout import LS_STATE_ACCOUNT_LAYOUT
from src.utils import get_account_info
from .conftest import call_instruction
import logging

logger = logging.getLogger(__name__)


def test_success_transaction(
        ref_keys: ReferentialKeys,
        strategy_config: LeverageStakingConfigExternal,
        main_test_account: Keypair,
):
    try:
        call_instruction(
            strategy_config=strategy_config,
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
            admin_authority=main_test_account,
        )
    except RPCException as exc:
        assert False, exc


@pytest.mark.parametrize(
    "key,value", [
        ("max_ltv", 100000000000),
        ("profit_percent", 20000000000),
        ("profit_calc_interval", 1000),
        ("max_pool_value", 100000000000000),
        ("profit_wallet", PublicKey("PRFQ1B51pEcdiRuBmY2ej3ustmsUbznh8qiFfRUdKp6"))
    ]
)
def test_success_change_strategy_config(
        ref_keys: ReferentialKeys,
        strategy_config: LeverageStakingConfigExternal,
        main_test_account: Keypair,
        key: str,
        value: Union[int, PublicKey]
):
    logger.info(f'Check strategy config key {key}, value - {value}')
    setattr(strategy_config, key, value)

    call_instruction(
        strategy_config=strategy_config,
        ls_state=cfg.init_ls_state,
        fee_payer=main_test_account,
        admin_authority=main_test_account
    )

    info = get_account_info(cfg.init_ls_state, LS_STATE_ACCOUNT_LAYOUT)
    actual_config = strategy_config.from_parsed_struct(info['config'])

    assert getattr(actual_config, key, None) == getattr(strategy_config, key, None)
