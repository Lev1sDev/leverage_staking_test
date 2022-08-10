import logging

import pytest
from solana.keypair import Keypair

from config import cfg
from src import (
    address,
    entities,
    utils,
)
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture(autouse=True, scope="session")
def main_test_account() -> Keypair:
    return utils.air_drop_for_account(20)


@pytest.fixture(scope="module")
def init_ls_state_for_feature(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
) -> Keypair:
    logger.info("Create initialized leveraged staking state")

    ls_keypair = create_ls_state_account(main_test_account)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_account.public_key,
    ).execute(fee_payer=main_test_account.public_key, signers=[main_test_account])

    logger.info(f"Create success: PublicKey: {ls_keypair.public_key}")

    return ls_keypair
