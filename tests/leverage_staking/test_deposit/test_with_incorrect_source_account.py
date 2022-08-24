import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import (
    entities,
)
from src.helpers import Wallet

from .conftest import call_instruction
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)


def test_fail_deposit_with_uninitialized_source_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    target_wallet: Keypair,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with uninitialized Source account
    Given
        - Initialized Leveraged staking state account
        - Target account
        - Main test wallet(Fee payer)
    When
        - Generate new Source wallet(Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect source walletException
    """
    logger.info("Generate uninitialized source keypair")
    source_wallet = Keypair.generate()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "insufficient lamports 0")


def test_fail_deposit_with_source_wallet_insufficient_funds(
    ref_keys: entities.ReferentialKeys,
    target_wallet: Keypair,
    main_test_wallet: Keypair,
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
        - Generate new Source wallet(Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate source keypair with insufficient funds")

    source_wallet = Keypair.generate()
    Wallet(keypair=source_wallet).air_drop_lamports(1)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=2,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "insufficient lamports 0")
