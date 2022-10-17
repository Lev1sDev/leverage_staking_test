from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from src.leverage_staking import LeverageStakingExecutor


def test_success_deposit_to_lido_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success DepositToLido transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
    When
        - Send instruction DepositToLido
    Then
        - Transaction success return correct signature
    """

    try:
        (
            LeverageStakingExecutor().deposit_to_lido(
                ls_state=init_ls_state_for_feature.public_key,
                ref_keys=ref_keys,
            )
        )
    except RPCException as exc:
        assert False, exc
