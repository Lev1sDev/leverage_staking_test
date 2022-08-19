import logging

import pytest
from solana.keypair import Keypair
from spl.token import (
    constants as spl_constants,
    instructions as spl_instructions,
)

from config import cfg
from src import (
    address,
    utils,
)

logger = logging.getLogger(__name__)


@pytest.fixture()
def target_wallet(init_ls_state_for_feature: Keypair, main_test_account: Keypair):
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )
    target_wallet = utils.create_spl_token_account(main_test_account, mint)
    amount = 100

    logger.info(f"Mint to target wallet {amount} txt lamports")

    spl_instructions.mint_to(
        spl_instructions.MintToParams(
            amount=amount,
            dest=target_wallet.public_key,
            mint=mint,
            mint_authority=main_test_account.public_key,
            program_id=spl_constants.TOKEN_PROGRAM_ID,
        )
    )
    return target_wallet
