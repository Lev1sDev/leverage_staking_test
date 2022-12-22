import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--amount",
        default=0.1,
        help="Amount for deposit",
        type=float,
        required=False,
    )


@pytest.fixture
def amount(request) -> float:
    return request.config.getoption("--amount")
