import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src.dex_connector import address
from src.dex_connector.executor import DexConnectorExecutor
from src.dex_connector.layout import SWAP_QUEUE_LAYOUT, WHIRLPOOL_STATE_LAYOUT
from src.entities import DexConfig
from src.helpers import Account
from tests.dex_connector.setup_swap.confitest import call as setup_swap_call

logger = logging.getLogger(__name__)


def call(
        config: DexConfig,
        authority: Keypair,
        source_mint: PublicKey,
        target_mint: PublicKey,
        payer: Keypair
):
    executor = DexConnectorExecutor()

    setup_swap_call(config=config, authority=authority, payer=payer)

    executor.make_swap_progress(
        source_mint=source_mint,
        target_mint=target_mint,
        authority=authority.public_key,
        whirlpool_program=cfg.dex_whirlpool_program.public_key,
        whirlpool_account=cfg.dex_whirlpool_account
    ).execute(fee_payer=payer.public_key, signers=[payer])


def test_success_transaction(
    main_test_wallet: Keypair,
    dex_authority: Keypair,
    main_dex_config: DexConfig,
    initialized_token_pair: PublicKey
):
    """
    MakeSwapProgress with correct params
    Given
        - Initialized token pair state
        - Test wallet (Fee payer)
    When
        - Send Setup Swap instruction
        - Send MakeSwapProgress instruction with correct params
    Then
        - Transaction succeed and returned correct signature
    """

    call(
        authority=dex_authority,
        source_mint=cfg.dex_primary_mint,
        target_mint=cfg.dex_secondary_mint,
        payer=main_test_wallet,
        config=main_dex_config
    )


def test_change_remaining_amount(
        main_test_wallet: Keypair,
        dex_authority: Keypair,
        main_dex_config: DexConfig,
        initialized_token_pair: PublicKey
):
    """
    Check remaining_amount field after MakeSwapProgress
    (Must using with test_success_transaction case)
    Given
        - Initialized token pair state
        - Test wallet (Fee payer)
    When
        - Send Setup Swap instruction with correct params
        - Send MakeSwapProgress instruction with correct params
        - Get swap queue account info
        - Get Swap request data from swap queue for current swap
    Then
        - remaining_amount in swap request less than amount_to_swap
    """

    call(
        authority=dex_authority,
        source_mint=cfg.dex_primary_mint,
        target_mint=cfg.dex_secondary_mint,
        payer=main_test_wallet,
        config=main_dex_config
    )

    swap_queue_pk = address.get_swap_queue(
        program_id=cfg.dex_program.public_key,
        market=dex_authority.public_key,
        source_mint=main_dex_config.primary_mint,
        target_mint=main_dex_config.secondary_mint,
    )

    logger.info(f'Check swap progress for queue: {swap_queue_pk}')
    queue_data = Account(public_key=swap_queue_pk).get_info(SWAP_QUEUE_LAYOUT)
    # Get second request data in swap queue because first element created via test_success_transaction
    assert queue_data.data[1].remaining_amount != queue_data.data[-1].amount_to_swap
