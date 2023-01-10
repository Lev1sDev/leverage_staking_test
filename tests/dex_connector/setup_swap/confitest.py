import logging

from solana.keypair import Keypair
from spl.token.instructions import get_associated_token_address

from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig

logger = logging.getLogger(__name__)


def call(
    config: DexConfig,
    authority: Keypair,
    payer: Keypair,
    swap_id: int = 1,
    amount: float = 0.2,
    impact: int = 20,
    single_swap_vol: int = None,
    price: int = None,
    executor: DexConnectorExecutor = None,
):
    logger.info("Get spl source wallet by first mint from dex_config")
    source_wallet = get_associated_token_address(
        config.mint_owner.public_key, config.primary_mint
    )
    logger.info("Get spl target wallet by second mint from dex_config")
    target_wallet = get_associated_token_address(
        config.mint_owner.public_key, config.secondary_mint
    )

    executor = executor or DexConnectorExecutor()

    executor.setup_swap(
        swap_id=swap_id,
        single_swap_vol=single_swap_vol,
        amount=amount,
        price=price,
        impact=impact,
        config=config,
        authority=authority.public_key,
        owner=config.mint_owner.public_key,
        source_wallet=source_wallet,
        target_wallet=target_wallet,
    ).execute(fee_payer=payer.public_key, signers=[payer, config.mint_owner])
