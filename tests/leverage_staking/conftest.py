import json
import logging

import pytest
import toml
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src import entities
from src.dex_connector import address as dex_address
from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig
from src.helpers import (
    Account,
    LSbot,
    Wallet,
)
from src.leverage_staking import (
    LeverageStakingExecutor,
    address,
)
from src.leverage_staking.layout import LS_STATE_LAYOUT
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session", autouse=True)
def check_ls_state_version(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
):
    """
    Check Leveraged Staking program version
    """
    logger.info(f"Check Leveraged Staking program version is {cfg.ls_program_version}")

    ls_keypair = create_ls_state_account(main_test_wallet)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    account_info = Account(ls_keypair.public_key).get_info(LS_STATE_LAYOUT)
    program_version = bytearray(account_info["program_version"][:-3]).decode()
    if cfg.ls_program_version != program_version:
        raise Exception("Incorrect Leveraged Staking program version")
