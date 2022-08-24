import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.transaction import Transaction
from spl.token import (
    constants as spl_constants,
    instructions as spl_instructions,
)

from config import cfg
from src import (
    address,
    utils,
)
from src.leverage_staking import entities
from src.utils import wait_transaction_finalized
from tests.leverage_staking.test_deposit.conftest import call_instruction

logger = logging.getLogger(__name__)


@pytest.fixture()
def source_wallet(init_ls_state_for_feature: Keypair):
    return utils.air_drop_for_account(20)


@pytest.fixture()
def target_wallet(
    init_ls_state_for_feature: Keypair,
    main_test_account: Keypair,
    ref_keys: entities.ReferentialKeys,
):
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )
    return utils.create_spl_token_account(main_test_account, mint)
