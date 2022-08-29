import pytest
from solana.keypair import Keypair

from config import cfg
from src import (
    address,
    utils,
)


@pytest.fixture()
def target_wallet(init_ls_state_for_feature: Keypair):
    return utils.air_drop_for_account(20)


@pytest.fixture()
def source_wallet(init_ls_state_for_feature: Keypair, main_test_account: Keypair):
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )
    return utils.create_spl_token_account(main_test_account, mint)
