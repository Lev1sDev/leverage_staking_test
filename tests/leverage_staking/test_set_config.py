from src import entities


def test_set_config_success_transaction(
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
):
    # la_executor = LeverageStakingExecutor()
    #
    # result = la_executor.set_config(
    #     strategy_config=strategy_config,
    #     admin_authority=cfg.source_keypair.public_key,
    #     la_state=cfg.init_la_state,
    # ).execute(fee_payer=cfg.source_keypair.public_key, signers=[cfg.source_keypair])
    # print(result)
    pass


def test_set_config_with_incorrect_params(
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
):
    # TODO parametrize ref_keys fields or strategy config
    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .set_config(strategy_config, ref_keys.admin_authority)
    #    .execute(cfg.funding_account)
    # )
    # TODO config must not change
    pass


def test_set_config_with_incorrect_admin_authority(
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
):
    # fake_admin_authority = PublicKey(1)

    # (
    #    la_executor.init(ref_keys, strategy_config)
    #    .set_config(strategy_config, fake_admin_authority)
    #    .execute(cfg.funding_account)
    # )
    # TODO must return error
    pass
