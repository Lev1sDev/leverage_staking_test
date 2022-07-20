import pytest
from solana.publickey import PublicKey

from src import entities
from src.executors import LeverageStakingExecutor


@pytest.fixture
def ref_keys() -> entities.ReferentialKeys:
    return entities.ReferentialKeys(
        solend_id=PublicKey('SLNHheGPQJTwykMrpTjj7k2PR5yp398dvC1zA4K18UG'),
        solend_lending_market=PublicKey('LMByELqvfsMv9hT6BYPUJyj84CfHXpnbGGd4XYUJBV8'),
        solend_sol_reserve=PublicKey('SRHbCdtJE3oBDRx14rgrq3tARZPzknnS44M6mDJMn8K'),
        solend_st_sol_reserve=PublicKey('STR8W2dtY71DPghT6pwVzmLBHueZfDiiEbZ9ZoiSRhs'),
        pyth_st_sol_price=PublicKey('STPGkJjUqa1vkQsMT5PsQT1Mnv1dLxkLiz2FDhqc4UK'),
        st_sol_swap_queue=PublicKey('SSQG4fPbk9Sv1uHuxpJ7NLXJK1FesrSmSWQM1PcDu6f'),
        ldo_swap_queue=PublicKey('LSQJHP5vcK9NMLREfN21fen9XsWuKDrUgujXFsA2tC9'),
        lido_id=PublicKey('LiDtY2E8iHoAnZR78DJas6jzh4pL7EtgWDZEKjyz2uF'),
        lido_state=PublicKey('LiS6tyR2CaGUHr5XLe8uXTrim22XwJLMcUcke2yjiPw'),
        st_sol_mint=PublicKey('STMciu3NwBxLJA9bruo2TU77b1Hh5dXpKyuh4HEmDGZ'),
        admin_authority=PublicKey('ADMFhxF5PPwJnjx9CDyXVUPuz5N4cVRw1nXsvTju27q2'),
    )


@pytest.fixture
def strategy_config() -> entities.LeverageStakingConfigExternal:
    return entities.LeverageStakingConfigExternal(
        min_ltv=10000000000,
        max_ltv=100000000000,
        profit_percent=20000000000,
        profit_calc_interval=1000,
        max_pool_value=100000000000000,
        profit_wallet=PublicKey('PRFQ1B51pEcdiRuBmY2ej3ustmsUbznh8qiFfRUdKp6'),
    )


@pytest.fixture(scope="session")
def la_executor() -> LeverageStakingExecutor:
    return LeverageStakingExecutor()
