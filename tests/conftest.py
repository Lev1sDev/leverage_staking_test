import pytest

from src import entities


@pytest.fixture
def ref_keys() -> entities.ReferentialKeys:
    return entities.ReferentialKeys(
        solend_id='1',
        solend_lending_market='1',
        solend_sol_reserve='1',
        solend_st_sol_reserve='1',
        solend_obligation='1',
        pyth_st_sol_price='1',
        st_sol_swap_queue='1',
        ldo_swap_queue='1',
        lido_id='1',
        lido_state='1',
        admin_authority='1',
    )


@pytest.fixture
def strategy_config() -> entities.LeverageStakingConfigExternal:
    return entities.LeverageStakingConfigExternal(
        min_ltv=[],
        max_ltv=[],
        profit_percent=[],
        profit_calc_interval=[],
        max_pool_value=[],
        profit_wallet=''
    )
