import logging

from solana.keypair import Keypair

from src.entities import DexConfig

from .conftest import call

logger = logging.getLogger(__name__)


def test_success_transaction(main_dex_config: DexConfig, main_test_wallet: Keypair):
    """
    InitializePair state with correct params
    Given
        - Token pair mints
        - Correct dex config (Getting from dex-config.yml on host)
        - Test wallet (fee payer)
    When
        - When send InitializePair instruction with correct params
    Then
        - Transaction succeed and returned correct signature
    """

    call(
        main_test_wallet=main_test_wallet,
        authority=main_test_wallet,
        market=main_test_wallet.public_key,
        config=main_dex_config,
    )
