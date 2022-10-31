from solana.keypair import Keypair
from solana.publickey import PublicKey

from src.entities import DexConfig

from .conftest import call


def test_success_transaction(
    initialized_token_pair: PublicKey,
    main_test_wallet: Keypair,
    dex_authority: Keypair,
    main_dex_config: DexConfig,
):
    """
    SetSwapConfig with correct params
    Given
        - Initialized Token pair state
        - Correct dex config (Getting from dex-config.yml on host)
        - Test wallet (fee payer)
    When
        - When send SetSwapConfig instruction with correct params
    Then
        - Transaction succeed and returned correct signature
    """
    call(authority=dex_authority, config=main_dex_config, fee_payer=main_test_wallet)
