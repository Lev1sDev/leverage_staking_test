from solana.keypair import Keypair

from config import cfg
from src import entities
from src.leverage_staking import LeverageStakingExecutor


def call(
        ref_keys: entities.ReferentialKeys,
        amount: int,
        main_test_account: Keypair,
        spl_txt_sol_account: Keypair,
):
    """
    Call instruction deposit
    @param ref_keys:
    @param amount:
    @param main_test_account:
    @param spl_txt_sol_account:
    """
    ls_state = cfg.init_ls_state
    result = (
        LeverageStakingExecutor()
            .update_exchange_rate(ls_state, ref_keys)
            .deposit(
            amount,
            ls_state=ls_state,
            source_wallet=main_test_account.public_key,
            target_wallet=spl_txt_sol_account.public_key,
        )
            .execute(
            fee_payer=main_test_account.public_key,
            signers=[main_test_account],
        )
    )
    return result
