from solana.keypair import Keypair

from config import cfg
from src.helpers import Account


DEFAULT_U_SIZE = (
    4224
    + (112 * 128 + 24 + 128 * 10000)
    + (40 * 240)
    + (1024 * 1024)
    - (40 * 240 - 24 * 240)
)

# ACCOUNT_SIZE = (
#       ProgramStateHeader
#       + WITHDRAW_QUEUE_DATA_AREA_SIZE
#       + (ExchangeRate * MAX_EXCHANGE_RATE_SAMPLES)
#       + (1024 * 1024)
#       - (EXCHANGE_RATE_HISTORY_SIZE - EXCHANGE_RATE_HISTORY_SIZE_V041)


def create_ls_state_account(payer: Keypair) -> Keypair:
    account = Keypair.generate()
    Account(keypair=account).create_native(
        payer=payer, space=DEFAULT_U_SIZE, program_id=cfg.ls_program.public_key
    )
    return account
