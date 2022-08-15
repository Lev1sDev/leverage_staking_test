import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from tests.leverage_staking.test_deposit.conftest import call_instruction


def test_fail_deposit_with_uninitialized_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with uninitialized Target account
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Main test account (Fee payer)
    When
        - Generate new Target account (Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect target account Exception
    """
    target_account = Keypair()

    with pytest.raises(RPCException):
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_account=source_account,
            target_account=target_account,
            ls_state=init_ls_state_for_feature,
        )
