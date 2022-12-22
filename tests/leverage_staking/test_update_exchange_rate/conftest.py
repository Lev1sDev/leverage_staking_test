import logging
import time

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src import entities
from src.helpers import Wallet
from src.leverage_staking import (
    LeverageStakingExecutor,
    address,
)
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture()
def init_ls_state_for_uxr(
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

    LeverageStakingExecutor().init_invest(
        ls_state=ls_keypair.public_key,
        ref_keys=ref_keys,
        c_sol_mint=cfg.sol_collateral_mint,
        admin_authority=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    LeverageStakingExecutor().set_rewards_ts(
        ls_state=ls_keypair.public_key,
        admin_authority=main_test_wallet.public_key,
        timestamp=int(time.time()),
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    logger.info(f"Create ls state success: PublicKey: {ls_keypair.public_key}")

    return ls_keypair


@pytest.fixture()
def txt_sol_spl_token_for_uxr(
    init_ls_state_for_uxr: Keypair, main_test_wallet: Keypair
) -> PublicKey:
    new_keypair = Keypair()
    mint = address.find_txt_sol_mint(
        init_ls_state_for_uxr.public_key, cfg.ls_program.public_key
    )
    Wallet(keypair=new_keypair).create_spl_token_account(main_test_wallet, mint)
    return new_keypair.public_key
