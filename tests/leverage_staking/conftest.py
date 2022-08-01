import time

import pytest
from solana.keypair import Keypair

from config import cfg
from src import (
    address,
    utils,
)


@pytest.fixture(autouse=True, scope="session")
def spl_txt_sol_account() -> Keypair:
    """
    Spl txt sol account
    """
    mint = address.find_txt_sol_mint(cfg.init_ls_state, cfg.LS_PROGRAM_ID)
    account = utils.create_spl_token_account(cfg.fee_payer_account, mint)
    # Waiting while account has been created in cluster
    time.sleep(15)
    return account


@pytest.fixture(autouse=True, scope="session")
def main_test_account() -> Keypair:
    """
    Native account (funder or fee payer)
    """
    return cfg.fee_payer_account
