import time

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)
from tests.utils import is_rpc_error_found


def call_instruction_with_timeout(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    ls_state: Keypair,
):
    LeverageStakingExecutor().update_exchange_rate(
        ls_state.public_key, ref_keys, main_test_wallet.public_key
    ).execute(
        fee_payer=main_test_wallet.public_key,
        signers=[main_test_wallet],
    )
    time.sleep(1)
    result = (
        LeverageStakingExecutor()
        .deposit(
            ref_keys=ref_keys,
            amount=amount,
            ls_state=ls_state.public_key,
            source_wallet=sol_spl_token_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            user_transfer_authority=main_test_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet],
        )
    )
    return result


def test_fail_deposit_update_exchange_rate_lifetime(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Test update exchange rate lifetime
    Given
       - Initialized Leveraged staking state account
        - Source account
        - Target account
        - main test account (Fee payer)
    When
        - Send UpdateExchangeRate instruction with correct params
        - Wait 1 seconds
        - Send Deposit instruction with correct params
    Then
        - Return ExchangeRateLifeTime RpcException
    """
    with pytest.raises(RPCException) as exc:
        call_instruction_with_timeout(
            ref_keys=ref_keys,
            amount=100,
            main_test_wallet=main_test_wallet,
            sol_spl_token_wallet=sol_spl_token_wallet,
            txt_sol_spl_token_wallet=txt_sol_spl_token_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "exchange rate is too old and needs to be updated")
