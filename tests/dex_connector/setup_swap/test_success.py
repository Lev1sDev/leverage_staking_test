import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token.instructions import get_associated_token_address

from config import cfg
from src.dex_connector import address
from src.dex_connector.entities import SwapQueue
from src.entities import DexConfig

from .confitest import call

logger = logging.getLogger(__name__)

SWAP_AMOUNT = 10


def test_success_transaction(
    main_test_wallet: Keypair,
    dex_authority: Keypair,
    main_dex_config: DexConfig,
    initialized_token_pair: PublicKey,
):
    call(config=main_dex_config, payer=main_test_wallet, authority=dex_authority)


def test_check_target_wallet_value_after_setup_swap(
    initialized_token_pair: PublicKey,
    main_dex_config: DexConfig,
    dex_authority: Keypair,
    main_test_wallet: Keypair,
):
    call(config=main_dex_config, payer=main_test_wallet, authority=dex_authority)

    swap_queue_pk = address.get_swap_queue(
        program_id=cfg.dex_program.public_key,
        market=dex_authority.public_key,
        source_mint=main_dex_config.primary_mint,
        target_mint=main_dex_config.secondary_mint,
    )

    logger.info("Get queue info")
    resp = Client(cfg.validator).get_account_info(swap_queue_pk)
    swap_queue = SwapQueue.from_rpc_resp(resp)

    logger.info("Check target wallet value after add swap to queue")
    target_wallet = get_associated_token_address(
        main_dex_config.mint_owner.public_key, main_dex_config.secondary_mint
    )

    assert swap_queue.data[-1].target_wallet == target_wallet
