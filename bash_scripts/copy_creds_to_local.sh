if [ -z "${SSH_USER}" ]; then
  echo 'Set SSH_USER user for leveraged-staking-test.tx-int.net'
else
  mkdir ./.creds
  mkdir ./.creds/static_keys
  mkdir ./.creds/dex_connector
  mkdir ./.creds/lido_mock

  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/identity.json ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/lido_mock/stsol_mint_address ./.creds/lido_mock/


  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/fake-pyth ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/lsbot ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/solend-mock ./.creds/
if [ ! -f ./.creds/logging_settings.toml ]; then
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/logging_settings.toml ./.creds/
fi
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/spl_record-keypair.json ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/leveraged_staking_cli_config.toml ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/sol_price_addr ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/stsol_price_addr ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/sol_collateral_mint ./.creds/

  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/static_keys/solend_program_key.json ./.creds/static_keys/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/static_keys/leveraged_staking_program.json ./.creds/static_keys/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/static_keys/gas_wallet.json ./.creds/static_keys/

  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/dex_connector/dex_connector-keypair.json ./.creds/dex_connector/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/dex_connector/dex-configs.yml ./.creds/dex_connector/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/dex_connector/whirlpool-keypair.json ./.creds/dex_connector/
  scp "${SSH_USER}"@leveraged-staking-test.tx-int.net:/home/sol/dex_connector/whirlpool_pool_pubkey ./.creds/dex_connector/
fi
