from solana.keypair import Keypair

from src import entities


def test_init_success(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # # create new state
    # ls_state = Keypair().public_key
    #
    # result = LeverageStakingExecutor().init(
    #     ref_keys=ref_keys,
    #     strategy_config=strategy_config,
    #     ls_state=ls_state,
    #     funder_account=main_test_account.public_key,
    # ).execute(fee_payer=main_test_account.public_key, signers=[main_test_account])

    # print(result)
    pass


def test_re_init_fail(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .init(ref_keys, strategy_config)
    #    .execute(cfg.funding_account)
    # )
    pass
    # TODO init must be failed
