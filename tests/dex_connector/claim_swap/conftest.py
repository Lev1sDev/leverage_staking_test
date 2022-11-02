from solana.keypair import Keypair

from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig
from tests.dex_connector.setup_swap.confitest import call as setup_swap_call


def call(
    config: DexConfig,
    authority: Keypair,
    payer: Keypair,
    with_setup_swap: bool = True,
    executor: DexConnectorExecutor = None,
):
    if with_setup_swap:
        setup_swap_call(config=config, authority=authority, payer=payer)

    executor = executor or DexConnectorExecutor()

    executor.claim_swap(
        dex_config=config,
        authority=authority.public_key,
    ).execute(fee_payer=payer.public_key, signers=[payer])
