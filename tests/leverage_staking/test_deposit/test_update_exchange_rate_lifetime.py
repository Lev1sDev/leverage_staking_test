import time

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from config import cfg
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)


def call_instruction_with_timeout(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    ls_state = cfg.init_ls_state
    LeverageStakingExecutor().update_exchange_rate(ls_state, ref_keys).execute(
        fee_payer=main_test_account.public_key,
        signers=[main_test_account],
    )
    time.sleep(1)
    result = (
        LeverageStakingExecutor()
        .deposit(
            amount,
            ls_state=ls_state,
            source_wallet=main_test_account.public_key,
            target_wallet=spl_txt_sol_account.public_key,
        )
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[main_test_account],
        )
    )
    return result


def test_fail_deposit_update_exchange_rate_lifetime(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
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
    with pytest.raises(RPCException):
        call_instruction_with_timeout(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            spl_txt_sol_account=spl_txt_sol_account,
        )
