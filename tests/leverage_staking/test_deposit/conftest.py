from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants as spl_constants
from spl.token.client import Token

from config import cfg
from src.helpers import Wallet
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)


def call_instruction(
    ref_keys: entities.ReferentialKeys,
    amount: int,
    main_test_wallet: Keypair,
    source_wallet: Keypair,
    target_wallet: Keypair,
    ls_state: Keypair,
):
    """
    Call instruction deposit
    """
    result = (
        LeverageStakingExecutor()
        .update_exchange_rate(
            ls_state.public_key,
            ref_keys,
            main_test_wallet.public_key)
        .deposit(
            amount,
            ls_state=ls_state.public_key,
            source_wallet=source_wallet.public_key,
            target_wallet=target_wallet.public_key,
            user_transfer_authority=main_test_wallet.public_key
        )
        .execute(
            fee_payer=main_test_wallet.public_key,
            signers=[main_test_wallet, source_wallet],
        )
    )
    return result


def incorrect_txt_sol_mint():
    sender = Keypair.from_seed(bytes([8] * PublicKey.LENGTH))
    Wallet(keypair=sender).air_drop_sol(20)

    return Token.create_mint(
        conn=Client(cfg.validator),
        payer=sender,
        mint_authority=sender.public_key,
        decimals=9,
        program_id=spl_constants.TOKEN_PROGRAM_ID,
    )
