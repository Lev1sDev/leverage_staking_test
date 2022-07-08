from config import cfg
from src import (
    entities,
    executors,
)


def test_init_success(ref_keys: entities.ReferentialKeys, strategy_config: entities.LeverageStakingConfigExternal):
    executor = executors.LeverageStakingExecutor()

    result = executor.init(
        ref_keys, strategy_config
    ).execute(
        cfg.funding_account
    )

    assert result
