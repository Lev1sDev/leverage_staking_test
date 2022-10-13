import logging
import time

from solana.keypair import Keypair
from solana.publickey import PublicKey
from spl.token.instructions import get_associated_token_address

from config import cfg
from src.dex_connector import address
from src.dex_connector.executor import DexConnectorExecutor
from src.dex_connector.layout import SWAP_QUEUE_LAYOUT
from src.helpers import Account

logger = logging.getLogger(__name__)


def make_full_swap(
        self,
        source_mint: PublicKey,
        target_mint: PublicKey,
        authority: PublicKey,
        whirlpool_account: PublicKey,
        whirlpool_program: PublicKey,
        payer: Keypair,
        step_timeout: int = 5,  # in seconds
):
    logger.info("Get spl source wallet by first mint from dex_config")
    source_wallet = get_associated_token_address(
        cfg.mint_owner.public_key, cfg.primary_mint
    )
    logger.info("Get spl target wallet by second mint from dex_config")
    target_wallet = get_associated_token_address(
        cfg.mint_owner.public_key, cfg.secondary_mint
    )

    logger.info(f'Start full swap for wallets: {source_wallet} and {target_wallet}')

    swap_queue_pk = address.get_swap_queue(
        program_id=self.MAIN_PROGRAM_ID, source_mint=source_mint, target_mint=target_mint, market=authority
    )

    while True:

        logger.info(f'Run make swap progress for queue: {swap_queue_pk}')

        self.make_swap_progress(
            source_mint=source_mint,
            target_mint=target_mint,
            authority=authority,
            whirlpool_account=whirlpool_account,
            whirlpool_program=whirlpool_program
        ).execute(fee_payer=payer.public_key, signers=[payer])

        logger.info(f'Check swap progress for queue: {swap_queue_pk}')

        queue_data = Account(public_key=swap_queue_pk).get_info(SWAP_QUEUE_LAYOUT)
        remaining_amount = queue_data.data[0].remaining_amount
        swapped_amount = queue_data.data[0].swapped_amount

        logger.info(f'remaining_amount -  {remaining_amount}; swapped_amount - {swapped_amount}')

        if remaining_amount != 0:
            logger.info(f'Wait {step_timeout} seconds for next swap...')
            time.sleep(step_timeout)
        else:
            break

    logger.info('Full swap complete')
