import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from src.leverage_staking import LeverageStakingExecutor
from tests.utils import is_rpc_error_found


def test_invalid_amount(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check failed DepositToLido transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
    When
        - Send instruction DepositToLido
    Then
        - Transaction failed: invalid amount
    """

    with pytest.raises(RPCException) as exc:
        (
            LeverageStakingExecutor()
            .deposit_to_lido(
                ls_state=init_ls_state_for_feature.public_key,
                ref_keys=ref_keys,
            )
            .execute(
                fee_payer=main_test_wallet.public_key,
                signers=[main_test_wallet],
            )
        )
    assert is_rpc_error_found(exc, "too small deposit")
