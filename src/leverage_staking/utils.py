from solana.keypair import Keypair

from config import cfg
from src.helpers import Account

DEFAULT_U_SIZE = 112 * 128 + 4032


def create_ls_state_account(payer: Keypair) -> Keypair:
    account = Keypair.generate()
    Account(keypair=account).create_native(
        payer=payer, space=DEFAULT_U_SIZE, program_id=cfg.ls_program.public_key
    )
    return account
