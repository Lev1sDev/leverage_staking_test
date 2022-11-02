import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities
from src.helpers import Wallet
from tests.utils import is_rpc_error_found

from .conftest import call_instruction

logger = logging.getLogger(__name__)


def test_fail_deposit_with_invalid_source_wallet(
    init_ls_state_for_feature: Keypair,
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    txt_sol_spl_token_wallet: PublicKey,
    session_initialized_token_pair: PublicKey,
):
    """
    Check Deposit instruction with uninitialized Source account
    Given
        - Initialized Leveraged staking state account
        - Target account (txt_sol_spl_token_wallet)
        - Main test wallet (Fee payer)
    When
        - Generate new invalid Source wallet
        - Send Deposit Instruction
    Then
        - Raise Incorrect source walletException
    """
    logger.info("Generate invalid source keypair")

    mint = Keypair()
    Wallet(keypair=mint).create_mint_account(main_test_wallet)

    source_wallet = Keypair()
    Wallet(keypair=source_wallet).create_spl_token_account(
        main_test_wallet, mint.public_key
    )

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            source_wallet=source_wallet.public_key,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "invalid account")


def test_fail_deposit_with_source_wallet_insufficient_funds(
    ref_keys: entities.ReferentialKeys,
    txt_sol_spl_token_wallet: PublicKey,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
     Test check fail transaction with source wallet has insufficient funds
    Given
        - Initialized Leveraged staking state account
        - Main test account (Fee payer)
        - Target account (txt_sol_spl_token_wallet)
    When
        - Generate new Source wallet(Keypair.generate())
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate source keypair with insufficient funds")

    source_transfer_wallet = Keypair()
    Wallet(keypair=source_transfer_wallet).air_drop_sol(10)

    source_wallet = Keypair()
    Wallet(keypair=source_wallet).create_native_spl_token_account(
        main_test_wallet, source_transfer_wallet, 10
    )

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=100,
            source_wallet=source_wallet.public_key,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "insufficient funds")
