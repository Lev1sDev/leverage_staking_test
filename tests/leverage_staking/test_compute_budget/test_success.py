from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from src.leverage_staking import LeverageStakingExecutor


def test_success_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success ComputeBudget transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
    When
        - Send instruction ComputeBudget
    Then
        - Transaction success return correct signature
    """

    try:
        (
            LeverageStakingExecutor()
            .compute_budget(
                ls_state=init_ls_state_for_feature.public_key,
            )
            .execute(
                fee_payer=main_test_wallet.public_key,
                signers=[main_test_wallet],
            )
        )
    except RPCException as exc:
        assert False, exc
