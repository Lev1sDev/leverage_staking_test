import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src import entities, utils
from tests.leverage_staking.test_deposit.conftest import call_instruction

logger = logging.getLogger(__name__)


INCORRECT_TXT_SOL_MINT = PublicKey('tAMR2unjcGgnFRnZCLMARNhopMhyC8VKY5qJJwTiuTv')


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
    logger.info("Generate uninitialized target keypair")
    target_account = Keypair()

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_account=source_account,
            target_account=target_account,
            ls_state=init_ls_state_for_feature,
        )
    print(exc)


def test_fail_deposit_with_incorrect_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with Target account for incorrect txtSOL mint
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account for incorrect txtSOL mint
        - Main test account (Fee payer)
    When
        - Send Deposit Instruction
    Then
        - Raise Incorrect target account Exception
    """
    logger.info("Generate target keypair for incorrect txtSOL mint")
    mint = INCORRECT_TXT_SOL_MINT
    target_account = utils.create_spl_token_account(main_test_account, mint)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_account=source_account,
            target_account=target_account,
            ls_state=init_ls_state_for_feature,
        )
    print(exc)


def test_fail_deposit_with_unrelated_txt_sol_mint(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_account: Keypair,
    source_account: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check Deposit instruction with Target account unrelated txtSOL mint
    Given
        - Initialized Leveraged staking state account
        - Source account
        - Target account unrelated txtSOL mint
        - Main test account (Fee payer)
    When
        - Send Deposit Instruction
    Then
        - Raise Incorrect target account Exception
    """
    logger.info("Generate target keypair unrelated txtSOL mint")
    target_account = utils.air_drop_for_account(20)

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            main_test_account=main_test_account,
            source_account=source_account,
            target_account=target_account,
            ls_state=init_ls_state_for_feature,
        )
    print(exc)
