import logging
from typing import Union

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src.entities import ReferentialKeys, LeverageStakingConfigExternal
from .conftest import call_instruction

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "key,value", [
        ("max_ltv", 0),
        ("profit_percent", 0),
        ("profit_calc_interval", 0),
        ("max_pool_value", 0),
        ("profit_wallet", PublicKey(1))
    ]
)
def test_fail_set_config_with_incorrect_params(
        ref_keys: ReferentialKeys,
        strategy_config: LeverageStakingConfigExternal,
        main_test_account: Keypair,
        key: str,
        value: Union[int, PublicKey]
):
    """
        Set config with incorrect params
        Given
            - Initialized Leveraged staking state account
            - Default main test account(fee payer)
        When
            - Execute set config with incorrect strategy config parameters
        Then
            - Transaction must be return RpcException
    """
    logger.info(f'Check invalid strategy config key {key}, value - {value}')

    setattr(strategy_config, key, value)

    with pytest.raises(RPCException):
        call_instruction(
            strategy_config=strategy_config,
            ls_state=cfg.init_ls_state,
            fee_payer=main_test_account,
            admin_authority=main_test_account,
        )
