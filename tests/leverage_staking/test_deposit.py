from config import cfg
from src import (
    entities,
    utils,
)
from src.executors import LeverageStakingExecutor


def test_success_deposit(ref_keys: entities.ReferentialKeys):
    la_state = cfg.init_la_state
    new_account = utils.create_spl_token_account(cfg.init_la_state, cfg.source_keypair)

    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(la_state, ref_keys)
        .deposit(
            1,
            la_state=la_state,
            source_wallet=cfg.source_keypair.public_key,
            target_wallet=new_account.public_key,
        )
        .execute(
            fee_payer=cfg.source_keypair.public_key,
            signers=[cfg.source_keypair],
        )
    )

    print(result)
