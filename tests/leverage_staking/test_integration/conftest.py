import pytest
from solana.keypair import Keypair

from config import cfg
from src import (
    address,
    utils,
)
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)


@pytest.fixture()
def sol_wallet(init_ls_state_for_feature: Keypair):
    return utils.air_drop_for_account(20)


@pytest.fixture()
def txt_sol_spl_token_wallet(
    init_ls_state_for_feature: Keypair, main_test_account: Keypair
):
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )
    return utils.create_spl_token_account(main_test_account, mint)


def call_withdraw(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_account: Keypair,
    source_account: Keypair,
    target_account: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction SetupWithdraw and ClaimWithdraw
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(ls_state.public_key, ref_keys)
        .setup_withdraw(
            amount=amount,
            ls_state=ls_state.public_key,
            source_wallet=source_account.public_key,
            target_wallet=target_account.public_key,
            admin_authority=main_test_account.public_key,
        )
        .claim_withdraw(
            ls_state=ls_state.public_key,
            source_wallet=source_account.public_key,
            target_wallet=target_account.public_key,
        )
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[main_test_account],
        )
    )
    return result
