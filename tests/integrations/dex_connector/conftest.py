import pytest
from solana.publickey import PublicKey

from src.entities import DexConfig


def pytest_addoption(parser):
    parser.addoption(
        "--swap_amount",
        default=0.2,
        help="Amount tokens for swap",
        type=float,
        required=False,
    )
    parser.addoption(
        "--price_impact",
        action="store",
        default=20,
        help="Price impact for swap",
        type=int,
        required=False,
    )
    parser.addoption(
        "--single_swap_vol",
        action="store",
        default=100000000,
        help="Use in dex-settings",
        type=int,
        required=False,
    )
    parser.addoption(
        "--slots_to_relax",
        action="store",
        default=1,
        type=int,
        help="Use in dex-settings",
        required=False,
    )
    parser.addoption(
        "--spl_mint_from",
        action="store",
        type=str,
        help="Spl token mint for swap source",
        required=False,
    )
    parser.addoption(
        "--spl_mint_to",
        action="store",
        type=str,
        help="Spl token mint for swap destination",
        required=False,
    )


@pytest.fixture
def spl_mint_from(request, main_dex_config: DexConfig) -> PublicKey:
    mint_from = request.config.getoption("--spl_mint_from")
    return PublicKey(mint_from) if mint_from else main_dex_config.secondary_mint


@pytest.fixture
def spl_mint_to(request, main_dex_config: DexConfig) -> PublicKey:
    minty_to = request.config.getoption("--spl_mint_to")
    return PublicKey(minty_to) if minty_to else main_dex_config.primary_mint


@pytest.fixture
def swap_amount(request) -> float:
    return request.config.getoption("--swap_amount")


@pytest.fixture
def slots_to_relax(request) -> int:
    return request.config.getoption("--slots_to_relax")


@pytest.fixture
def price_impact(request) -> int:
    return request.config.getoption("--price_impact")


@pytest.fixture
def single_swap_vol(request) -> int:
    return request.config.getoption("--single_swap_vol")
