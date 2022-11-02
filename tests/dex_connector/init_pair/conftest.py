from solana.keypair import Keypair
from solana.publickey import PublicKey

from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig


def call(
    main_test_wallet: Keypair,
    authority: Keypair,
    market: PublicKey,
    config: DexConfig,
    executor: DexConnectorExecutor = None,
):
    executor = executor or DexConnectorExecutor()
    executor.initialize_pair(
        main_test_wallet=main_test_wallet.public_key,
        config=config,
        authority=authority.public_key,
        market=market,
    ).execute(
        fee_payer=main_test_wallet.public_key, signers=[main_test_wallet, authority]
    )
