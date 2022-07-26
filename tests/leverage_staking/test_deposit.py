from config import cfg
from src.executors import LeverageStakingExecutor


def test_success_deposit():
    la_executor = LeverageStakingExecutor()

    result = la_executor.deposit(
        1,
        la_state=cfg.init_la_state,
        admin_authority=cfg.admin_authority.public_key,
        source_wallet=cfg.source_keypair.public_key,
        target_wallet=cfg.target_keypair.public_key,
    ).execute(
        fee_payer=cfg.admin_authority.public_key,
        signers=[cfg.admin_authority, cfg.source_keypair],
    )

    print(result)
