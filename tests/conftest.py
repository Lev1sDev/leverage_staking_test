import os

import pytest
import toml
from solana.publickey import PublicKey

from config import CREDS_DIR
from src import entities


@pytest.fixture()
def ref_keys() -> entities.ReferentialKeys:
    with open(os.path.join(CREDS_DIR, "leveraged_staking_cli_config.toml")) as f:
        data = toml.load(f)["ref_keys"]
        return entities.ReferentialKeys(**{k: PublicKey(v) for k, v in data.items()})


@pytest.fixture()
def strategy_config() -> entities.LeverageStakingConfigExternal:
    with open(os.path.join(CREDS_DIR, "leveraged_staking_cli_config.toml")) as f:
        data = toml.load(f)["strategy_config"]
        return entities.LeverageStakingConfigExternal(
            min_ltv=data["min_ltv"],
            max_ltv=data["max_ltv"],
            profit_percent=data["profit_percent"],
            profit_calc_interval=data["profit_calc_interval"],
            max_pool_value=data["max_pool_value"],
            profit_wallet=PublicKey(data["profit_wallet"]),
        )
