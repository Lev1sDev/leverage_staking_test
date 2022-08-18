import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import (
    entities,
    utils,
)

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_fail_deposit_with_uninitialized_source_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    target_account: Keypair,
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with uninitialized Source account
    Given
        - Initialized Leveraged staking state account
        - Target account
        - Main test account (Fee payer)
    When
        - Generate new Source account (Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect source account Exception
    """
    logger.info("Generate uninitialized source keypair")
    source_account = Keypair.generate()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )

    print(exc)


def test_fail_deposit_with_source_wallet_insufficient_funds(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    target_account: Keypair,
    main_test_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
     Test check fail transaction with source wallet has insufficient funds
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Main test account (Fee payer)
        - Target account
    When
        - Generate new Source account (Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect target account Exception
    """
    logger.info("Generate source keypair with insufficient funds")
    source_account = utils.air_drop_for_account(0.5)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            source_account=source_account,
            target_account=target_account,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )
    print(exc)
