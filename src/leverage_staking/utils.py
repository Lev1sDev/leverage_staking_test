from solana.keypair import Keypair

from src.utils import create_native_account

DEFAULT_U_SIZE = 112 * 128 + 4032


def create_ls_state_account(payer: Keypair) -> Keypair:
    account = Keypair.generate()
    return create_native_account(account=account, payer=payer, space=DEFAULT_U_SIZE)
