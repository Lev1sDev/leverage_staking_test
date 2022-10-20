import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src.helpers import Wallet
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities, address,
)


def call_deposit_instruction(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_wallet: Keypair,
    source_wallet: PublicKey,
    target_wallet: PublicKey,
    ls_state: Keypair,
):
    """
    Call instruction deposit
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(
            ls_state.public_key,
            ref_keys,
            main_test_wallet.public_key,
        )
        .deposit(
            ref_keys=ref_keys,
            amount=amount,
            ls_state=ls_state.public_key,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            user_transfer_authority=main_test_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result
