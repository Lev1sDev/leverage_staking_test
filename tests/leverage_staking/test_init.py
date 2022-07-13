from src import entities
from src.executors import LeverageStakingExecutor


def test_init_success(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # la_executor.init(ref_keys, strategy_config).execute(cfg.funding_account)
    pass
    # TODO init must be success


def test_re_init_fail(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .init(ref_keys, strategy_config)
    #    .execute(cfg.funding_account)
    # )
    pass
    # TODO init must be failed
