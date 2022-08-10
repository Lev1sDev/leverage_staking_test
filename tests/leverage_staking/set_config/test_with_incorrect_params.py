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
from tests.utils import is_rpc_error_found

from .conftest import call_instruction

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "key,value",
    [
        ("max_ltv", 10000000000000000000),
        ("min_ltv", 10000000000000000000),
        ("profit_percent", 10000000000000000000),
        ("profit_calc_interval", 10000000000000000000),
        ("max_pool_value", 10000000000000000000),
    ],
)
def test_fail_set_config_with_incorrect_params(
    ref_keys: ReferentialKeys,
    strategy_config: LeverageStakingConfigExternal,
    main_test_account: Keypair,
    key: str,
    value: Union[int, PublicKey],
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
    logger.info(f"Check invalid strategy config key {key}, value - {value}")

    setattr(strategy_config, key, value)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            main_test_account=main_test_account,
        )

    result = is_rpc_error_found(exc, "Invalid config")
    assert result
