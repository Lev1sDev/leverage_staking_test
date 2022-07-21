import json
import os
from typing import List

import pytest
import toml
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import (
    ROOT_DIR,
    cfg,
)
from src import entities
from src.executors import LeverageStakingExecutor

CREDS_DIR = os.path.join(ROOT_DIR, ".creds")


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


@pytest.fixture(autouse=True, scope="session")
def initialized_leverage_staking_state():
    return PublicKey(cfg.init_la_state)


@pytest.fixture(autouse=True, scope="session")
def la_executor() -> LeverageStakingExecutor:
    return LeverageStakingExecutor()


@pytest.fixture(autouse=True, scope="session")
def founder_keypair() -> Keypair:
    with open(os.path.join(CREDS_DIR, "founder_keypair.json")) as f:
        return Keypair.from_seed(json.loads(f.read())[:32])
