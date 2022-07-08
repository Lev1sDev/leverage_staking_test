from solana.publickey import PublicKey

from config import cfg
from src import entities
from src.executors import LeverageStakingExecutor


def test_set_config_success(
    executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    result = (
        executor.init(ref_keys, strategy_config)
        .set_config(strategy_config, ref_keys.admin_authority)
        .execute(cfg.funding_account)
    )
    # TODO check if config changed


def test_set_config_with_incorrect_params(
    executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # TODO parametrize ref_keys fields or strategy config
    result = (
        executor.init(ref_keys, strategy_config)
        .set_config(strategy_config, ref_keys.admin_authority)
        .execute(cfg.funding_account)
    )
    # TODO config must not change


def test_set_config_with_incorrect_admin_authority(
    executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    fake_admin_authority = PublicKey(1)

    result = (
        executor.init(ref_keys, strategy_config)
        .set_config(strategy_config, fake_admin_authority)
        .execute(cfg.funding_account)
    )
    # TODO must return error
