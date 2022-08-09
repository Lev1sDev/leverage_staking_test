from solana.keypair import Keypair

from config import cfg
from src.utils import create_new_account

DEFAULT_U_SIZE = 112 * 128 + 4032


def create_ls_state_account(fee_payer: Keypair) -> Keypair:
    return create_new_account(
        fee_payer=fee_payer, program_id=cfg.ls_program_id, space=DEFAULT_U_SIZE
    )
