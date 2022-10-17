from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.leverage_staking import LeverageStakingExecutor


def test_success_swap_and_pay_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
    ls_initialized_token_pair: PublicKey,
):
    """
    Check success SwapAndPay transaction
    Given
        - Initialized Leveraged staking state account
        - main test account (Fee payer)
        - initialized token pair
    When
        - Send instruction SwapAndPay
    Then
        - Transaction success return correct signature
    """

    try:
        (
            LeverageStakingExecutor().swap_and_pay(
                ls_state=init_ls_state_for_feature.public_key,
                ref_keys=ref_keys,
                initialized_token_pair=ls_initialized_token_pair,
                dex_con_setup_owner=main_test_wallet.public_key,
            )
        )
    except RPCException as exc:
        assert False, exc
