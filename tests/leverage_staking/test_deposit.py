from solana.keypair import Keypair

from src import entities


def test_success_deposit(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    spl_txt_sol_account: Keypair,
):
    pass
    # ls_state = cfg.init_ls_state
    #
    # result = (
    #     LeverageStakingExecutor()
    #         .update_exchange_rate(ls_state, ref_keys)
    #         .deposit(
    #         1,
    #         ls_state=ls_state,
    #         source_wallet=main_test_account.public_key,
    #         target_wallet=spl_txt_sol_account.public_key,
    #     )
    #         .execute(
    #         fee_payer=main_test_account.public_key,
    #         signers=[main_test_account],
    #     )
    # )
    #
    # print(result)
