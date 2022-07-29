#!/bin/bash
if [ -z "${SOL_DIR}" ]; then
  echo 'SOL_DIR is not set. Use default /home/sol'
  SOL_DIR='/home/sol'
fi

if [ -z "${SOLANA_ROOT_DIR}" ]; then
  echo 'SOLANA_ROOT_DIR is not set. Use default /home/sol'
  SOLANA_ROOT_DIR='/home/sol'
fi

if [ -z "${VALIDATOR}" ]; then
  echo 'validator is not set. use default http://at-own-validator-05.tt-int.net:8899'
  VALIDATOR='http://at-own-validator-05.tt-int.net:8899'
fi

export PATH=${PATH}:$SOLANA_ROOT_DIR/.local/share/solana/install/active_release/bin

ENV_F_PATH=.env

rm -f $ENV_F_PATH
touch $ENV_F_PATH

echo "VALIDATOR=${VALIDATOR}" >>$ENV_F_PATH
echo "LEVERAGED_STAKING_CONFIG_PATH=leveraged_staking_cli_config.toml" >>$ENV_F_PATH
echo "FEE_PAYER_ACCOUNT=identity.json" >>$ENV_F_PATH
echo "INIT_ADMIN_AUTHORITY=static_keys/admin_authority.json" >>$ENV_F_PATH

LS_PROGRAM_ID=$(solana address -k "${SOL_DIR}/static_keys/leveraged_staking_program.json")
echo "LS_PROGRAM_ID=${LS_PROGRAM_ID}" >>$ENV_F_PATH

LS_ACC=$(cat $SOL_DIR/leveraged_staking_address)
echo "INIT_LEVERAGE_STAKING_STATE=${LS_ACC}" >>$ENV_F_PATH
