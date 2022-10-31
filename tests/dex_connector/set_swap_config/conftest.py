from solana.keypair import Keypair

from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig


def call(authority: Keypair, config: DexConfig, fee_payer: Keypair):
    return (
        DexConnectorExecutor()
        .set_swap_config(
            authority=authority.public_key,
            config=config,
        )
        .execute(fee_payer=fee_payer.public_key, signers=[fee_payer, authority])
    )
