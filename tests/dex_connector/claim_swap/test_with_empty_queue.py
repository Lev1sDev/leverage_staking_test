import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src.entities import DexConfig

from ...utils import is_rpc_error_found
from .conftest import call


def test_transaction_error_with_correct_params(
    main_test_wallet: Keypair,
    dex_authority: Keypair,
    main_dex_config: DexConfig,
    initialized_token_pair: PublicKey,
):
    """
    ClaimSwap with correct params without MakeSwapProgress
    Given
        - Initialized token pair state
        - Swap request in swap queue
    When
        - Send ClaimSwap instruction without make_swap_progress with correct params
    Then
        - Transaction return error
    """
    with pytest.raises(RPCException) as exc:
        call(config=main_dex_config, payer=main_test_wallet, authority=dex_authority)

    assert is_rpc_error_found(exc, "nothing to claim")
