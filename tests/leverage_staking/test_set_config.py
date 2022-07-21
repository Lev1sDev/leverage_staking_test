import base64

from solana.publickey import PublicKey
from solana.rpc.api import Client

from config import cfg
from src import entities
from src.executors import LeverageStakingExecutor


def test_set_config_success(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    initialized_leverage_staking_state: PublicKey,
    founder_keypair: PublicKey,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    strategy_config.min_ltv = 10000000001

    result = la_executor.set_config(strategy_config, ref_keys.admin_authority).execute(
        founder_keypair
    )


def test_set_config_with_incorrect_params(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # TODO parametrize ref_keys fields or strategy config
    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .set_config(strategy_config, ref_keys.admin_authority)
    #    .execute(cfg.funding_account)
    # )
    # TODO config must not change
    pass


def test_set_config_with_incorrect_admin_authority(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # fake_admin_authority = PublicKey(1)

    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .set_config(strategy_config, fake_admin_authority)
    #    .execute(cfg.funding_account)
    # )
    # TODO must return error
    pass
