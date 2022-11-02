import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Wallet
from tests.leverage_staking.test_deposit.conftest import call_instruction
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)


def test_fail_deposit_with_uninitialized_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check Deposit instruction with uninitialized Target account
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Main test account (Fee payer)
    When
        - Generate new Target wallet(Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate uninitialized target keypair")
    target_wallet = Keypair()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            main_test_wallet=main_test_wallet,
            source_wallet=sol_spl_token_wallet,
            target_wallet=target_wallet.public_key,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "invalid target_wallet owner key")


def test_fail_deposit_with_incorrect_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check Deposit instruction with Target wallet for incorrect txtSOL mint
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target wallet for incorrect txtSOL mint
        - Main test account (Fee payer)
    When
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate target keypair for incorrect txtSOL mint")
    mint = Keypair()
    Wallet(keypair=mint).create_mint_account(main_test_wallet)

    target_wallet = Keypair()
    Wallet(keypair=target_wallet).create_spl_token_account(
        main_test_wallet,
        mint.public_key,
    )

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            main_test_wallet=main_test_wallet,
            source_wallet=sol_spl_token_wallet,
            target_wallet=target_wallet.public_key,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "Account not associated with this Mint")


def test_fail_deposit_with_unrelated_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check Deposit instruction with Target wallet unrelated txtSOL mint
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target wallet unrelated txtSOL mint
        - Main test account (Fee payer)
    When
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate target keypair unrelated txtSOL mint")

    target_wallet = Keypair.generate()
    Wallet(keypair=target_wallet).air_drop_sol(1)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            main_test_wallet=main_test_wallet,
            source_wallet=sol_spl_token_wallet,
            target_wallet=target_wallet.public_key,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "invalid target_wallet owner key")
