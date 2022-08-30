import logging
import time

import pytest
from solana.keypair import Keypair
from solana.rpc.api import Client

from config import cfg
from src import (
    address,
    entities,
)
from src.helpers import Wallet
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture(scope="module")
def init_ls_state_for_feature(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
) -> Keypair:
    logger.info("Create initialized leveraged staking state")

    ls_keypair = create_ls_state_account(main_test_wallet)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    logger.info(f"Create ls state success: PublicKey: {ls_keypair.public_key}")

    return ls_keypair


@pytest.fixture(scope="module")
def sol_wallet(init_ls_state_for_feature: Keypair):
    amount = 100

    logger.info(f"Create sol wallet address (PDA) and airdrop {amount} lamports")

    operational_authority = address.find_operational_authority(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )
    sol_wallet = address.create_sol_wallet_addr(operational_authority)

    client = Client(cfg.validator)
    client.request_airdrop(sol_wallet, amount)
    return sol_wallet


@pytest.fixture()
def txt_sol_spl_token_wallet(
    init_ls_state_for_feature: Keypair, main_test_wallet: Keypair
) -> Keypair:
    kp = Keypair.generate()
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )

    Wallet(keypair=kp).spl_create(payer=main_test_wallet, mint=mint)

    return kp
