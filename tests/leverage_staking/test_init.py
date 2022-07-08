from config import cfg
from src import entities
from src.executors import LeverageStakingExecutor


def test_init_success(
    executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    result = executor.init(ref_keys, strategy_config).execute(cfg.funding_account)

    # TODO init must be success


def test_re_init_fail(
    executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    result = (
        executor.init(ref_keys, strategy_config)
        .init(ref_keys, strategy_config)
        .execute(cfg.funding_account)
    )

    # TODO init must be failed
