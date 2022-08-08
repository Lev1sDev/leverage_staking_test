if [ -z "${SSH_USER}" ]; then
  echo 'Set SSH_USER user for leveraged-staking-test.tt-int.net'
else
  mkdir ./.creds
  mkdir ./.creds/static_keys

  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/leveraged_staking_cli_config.toml ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/leveraged_staking_address ./.creds/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/identity.json ./.creds/

  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/static_keys/admin_authority.json ./.creds/static_keys/
  scp "${SSH_USER}"@leveraged-staking-test.tt-int.net:/home/sol/static_keys/leveraged_staking_program.json ./.creds/static_keys/
fi
