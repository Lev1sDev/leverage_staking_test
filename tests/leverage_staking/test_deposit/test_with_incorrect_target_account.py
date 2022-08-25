import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.core import RPCException
from spl.token import constants
from spl.token.client import Token

from config import cfg
from src import (
    entities,
    utils,
)
from tests.leverage_staking.test_deposit.conftest import call_instruction
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)

kp = Keypair.from_seed(bytes([8] * PublicKey.LENGTH))
sender = utils.air_drop_for_account(sol_amount=20, kp=kp)
INCORRECT_TXT_SOL_MINT = Token.create_mint(
        conn=Client(cfg.validator),
        payer=sender,
        mint_authority=sender.public_key,
        decimals=6,
        program_id=constants.TOKEN_PROGRAM_ID,
)


def test_fail_deposit_with_uninitialized_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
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
            amount=1,
            main_test_account=main_test_account,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "invalid target_wallet owner key")


def test_fail_deposit_with_incorrect_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with Target walletfor incorrect txtSOL mint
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
    mint = INCORRECT_TXT_SOL_MINT.pubkey
    target_wallet = utils.create_spl_token_account(main_test_account, mint)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "Account not associated with this Mint")


def test_fail_deposit_with_unrelated_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with Target walletunrelated txtSOL mint
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target walletunrelated txtSOL mint
        - Main test account (Fee payer)
    When
        - Send Deposit Instruction
    Then
        - Raise Incorrect target walletException
    """
    logger.info("Generate target keypair unrelated txtSOL mint")
    target_wallet = utils.air_drop_for_account(20)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_wallet=source_wallet,
            target_wallet=target_wallet,
            ls_state=init_ls_state_for_feature,
        )
    assert is_rpc_error_found(exc, "invalid target_wallet owner key")
