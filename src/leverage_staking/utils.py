from solana.keypair import Keypair

from config import cfg
from src.helpers import Account

DEFAULT_U_SIZE = 4256 + (112 * 128 + 8 + 128 * 10000) + (40 * 240) + (1024 * 1024)
# ACCOUNT_SIZE = (
#       ProgramStateHeader
#       + WITHDRAW_QUEUE_DATA_AREA_SIZE
#       + (ExchangeRate * MAX_EXCHANGE_RATE_SAMPLES)
#       + (1024 * 1024)


def create_ls_state_account(payer: Keypair) -> Keypair:
    account = Keypair.generate()
    Account(keypair=account).create_native(
        payer=payer, space=DEFAULT_U_SIZE, program_id=cfg.ls_program.public_key
    )
    return account
