import pytest
from solana.publickey import PublicKey

from src import (
    address,
    entities,
)
from src.executors import LeverageStakingExecutor


@pytest.fixture
def ref_keys() -> entities.ReferentialKeys:
    return entities.ReferentialKeys(
        solend_id=PublicKey(1),
        solend_lending_market=PublicKey(1),
        solend_sol_reserve=PublicKey(1),
        solend_st_sol_reserve=PublicKey(1),
        solend_obligation=PublicKey(1),
        pyth_st_sol_price=PublicKey(1),
        st_sol_swap_queue=PublicKey(1),
        ldo_swap_queue=PublicKey(1),
        lido_id=PublicKey(1),
        lido_state=PublicKey(1),
        admin_authority=PublicKey(1),
    )


@pytest.fixture
def strategy_config() -> entities.LeverageStakingConfigExternal:
    return entities.LeverageStakingConfigExternal(
        min_ltv=1,
        max_ltv=1,
        profit_percent=1,
        profit_calc_interval=1,
        max_pool_value=1,
        profit_wallet=PublicKey(1),
    )


@pytest.fixture
def admin_authority() -> PublicKey:
    return address.find_operational_authority()


@pytest.fixture(scope="session")
def la_executor() -> LeverageStakingExecutor:
    return LeverageStakingExecutor()
