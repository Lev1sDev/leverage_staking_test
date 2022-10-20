from solana.keypair import Keypair
from solana.publickey import PublicKey

from src.entities import DexConfig

from .conftest import call


def test_success_transaction(
    main_test_wallet: Keypair,
    dex_authority: Keypair,
    main_dex_config: DexConfig,
    initialized_token_pair: PublicKey,
):
    """
    CancelSwap with correct params
    Given
        - Initialized token pair state
        - Swap request in swap queue
    When
        - Send CancelSwap instruction with correct params
    Then
        - Transaction succeed and returned correct signature
    """
    call(config=main_dex_config, payer=main_test_wallet, authority=dex_authority)
