import logging

import pytest
from solana.keypair import Keypair

from config import cfg
from src import address
from src.helpers import Wallet
from src.leverage_staking import entities

logger = logging.getLogger(__name__)


@pytest.fixture()
def source_wallet() -> Keypair:
    kp = Keypair.generate()
    Wallet(keypair=kp).air_drop_sol(20)
    return kp


@pytest.fixture()
def target_wallet(
    init_ls_state_for_feature: Keypair,
    main_test_wallet: Keypair,
    ref_keys: entities.ReferentialKeys,
) -> Keypair:
    kp = Keypair.generate()

    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )

    Wallet(keypair=kp).spl_create(payer=main_test_wallet, mint=mint)

    return kp
