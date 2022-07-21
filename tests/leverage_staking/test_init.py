from solana.keypair import Keypair

from src import entities
from src.executors import LeverageStakingExecutor


def test_init_success(
    la_executor: LeverageStakingExecutor,
    ref_keys: entities.ReferentialKeys,
    founder_keypair: Keypair,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    la_state = Keypair().public_key

    result = la_executor.init(
        ref_keys,
        strategy_config,
        leverage_staking_state=la_state,
        founder=founder_keypair.public_key,
    ).execute(founder_keypair)

    print(result)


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
