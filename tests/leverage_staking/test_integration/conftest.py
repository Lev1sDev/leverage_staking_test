from solana.keypair import Keypair

from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)


def call_withdraw(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_wallet: Keypair,
    source_wallet: Keypair,
    target_wallet: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction SetupWithdraw and ClaimWithdraw
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(
            ls_state.public_key,
            ref_keys,
            main_test_wallet.public_key
        )
        .setup_withdraw(
            amount=amount,
            ls_state=ls_state.public_key,
            source_wallet=source_wallet.public_key,
            target_wallet=target_wallet.public_key,
            admin_authority=main_test_wallet.public_key,
        )
        .claim_withdraw(
            ls_state=ls_state.public_key,
            source_wallet=source_wallet.public_key,
            target_wallet=target_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result
