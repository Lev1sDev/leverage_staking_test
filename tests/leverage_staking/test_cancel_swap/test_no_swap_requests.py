import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.entities import DexConfig
from src.leverage_staking import LeverageStakingExecutor
from tests.utils import is_rpc_error_found


def test_no_swap_requests(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
    main_dex_config: DexConfig,
):
    """
    Check failed CancelSwap transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
        - initialized token pair
    When
        - Send instruction CancelSwap
    Then
        - Transaction failed: no swap requests which could be cancelled
    """

    with pytest.raises(RPCException) as exc:
        (
            LeverageStakingExecutor()
            .cancel_swap(
                ls_state=init_ls_state_for_feature.public_key,
                ref_keys=ref_keys,
                initialized_token_pair=session_initialized_token_pair,
                dex_con_setup_owner=main_test_wallet.public_key,
                authority=main_test_wallet.public_key,
                dex_config=main_dex_config,
            )
            .execute(
                fee_payer=main_test_wallet.public_key,
                signers=[main_test_wallet],
            )
        )
    assert is_rpc_error_found(exc, "no swap requests which could be cancelled")
