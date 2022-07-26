from solana.keypair import Keypair

from config import cfg
from src import entities
from src.executors import LeverageStakingExecutor


def test_init_success(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    la_state = Keypair().public_key
    la_executor = LeverageStakingExecutor()

    result = la_executor.init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        la_state=la_state,
        founder=cfg.founder_keypair.public_key,
    ).execute(fee_payer=cfg.founder_keypair.public_key, signers=[cfg.founder_keypair])

    print(result)


def test_re_init_fail(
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
