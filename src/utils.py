from solana import system_program
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.transaction import Transaction
from spl.token import (
    constants as spl_constance,
    instructions as spl_instructions,
)

from config import cfg
from src import address


def create_spl_token_account(la_state: PublicKey, main_acc: Keypair) -> Keypair:
    client = Client(cfg.validator)

    default_lamports = 100000000
    txt_sol_mint = address.find_txt_sol_mint(la_state)
    new_account = Keypair()

    transaction = Transaction(
        fee_payer=main_acc.public_key,
        recent_blockhash=client.get_recent_blockhash()["result"]["value"]["blockhash"],
        instructions=[
            # create native account
            system_program.create_account(
                system_program.CreateAccountParams(
                    from_pubkey=main_acc.public_key,
                    new_account_pubkey=new_account.public_key,
                    lamports=default_lamports,
                    space=spl_constance.ACCOUNT_LEN,
                    program_id=system_program.SYS_PROGRAM_ID,
                )
            ),
            # assign account to spl token program
            system_program.assign(
                system_program.AssignParams(
                    account_pubkey=new_account.public_key,
                    program_id=spl_constance.TOKEN_PROGRAM_ID,
                )
            ),
            # create spl account
            spl_instructions.initialize_account(
                spl_instructions.InitializeAccountParams(
                    program_id=spl_constance.TOKEN_PROGRAM_ID,
                    account=new_account.public_key,
                    mint=txt_sol_mint,
                    owner=main_acc.public_key,
                )
            ),
        ],
    )

    client.send_transaction(transaction, main_acc, new_account)

    return new_account
