if [ -z "${SSH_USER}" ]
then
  echo 'Set SSH_USER user for leveraged-staking-test.tt-int.net'
else
  mkdir ./.creds
  mkdir ./.creds/static_keys

  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/fake-pyth ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/solend-mock ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/spl_record-keypair.json ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/leveraged_staking_cli_config.toml ./.creds/

  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/static_keys/solend_program_key.json ./.creds/static_keys/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/static_keys/leveraged_staking_program.json ./.creds/static_keys/
fi
