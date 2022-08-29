import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants
from spl.token.client import Token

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
def source_wallet(init_ls_state_for_feature: Keypair):
    return utils.air_drop_for_account(20)


@pytest.fixture()
def target_wallet(init_ls_state_for_feature: Keypair, main_test_account: Keypair):
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program_id
    )
    return utils.create_spl_token_account(main_test_account, mint)


def call_instruction(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_account: Keypair,
    source_wallet: Keypair,
    target_wallet: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction deposit
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(ls_state.public_key, ref_keys)
        .deposit(
            amount,
            ls_state=ls_state.public_key,
            source_wallet=source_wallet.public_key,
            target_wallet=target_wallet.public_key,
        )
        .execute(
            fee_payer=main_test_account.public_key,
            signers=[source_wallet, main_test_account],
        )
    )
    return result


def incorrect_txt_sol_mint():
    kp = Keypair.from_seed(bytes([8] * PublicKey.LENGTH))
    sender = utils.air_drop_for_account(sol_amount=20, kp=kp)
    return Token.create_mint(
        conn=Client(cfg.validator),
        payer=sender,
        mint_authority=sender.public_key,
        decimals=6,
        program_id=constants.TOKEN_PROGRAM_ID,
    )
