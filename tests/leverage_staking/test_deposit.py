from config import cfg
from src.executors import LeverageStakingExecutor


def test_success_deposit():
    la_executor = LeverageStakingExecutor()

    result = la_executor.deposit(
        1,
        cfg.init_la_state,
        cfg.admin_authority.public_key,
    ).execute(
        cfg.admin_authority.public_key,
        [cfg.admin_authority]
    )

    print(result)
