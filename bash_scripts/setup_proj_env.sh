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
  echo 'validator is not set. use default http://at-own-validator-07.tx-int.net:8899'
  VALIDATOR='http://at-own-validator-07.tx-int.net:8899'
fi

export PATH=${PATH}:$SOLANA_ROOT_DIR/.local/share/solana/install/active_release/bin

ENV_F_PATH=.env

rm -f $ENV_F_PATH
touch $ENV_F_PATH

echo "VALIDATOR=${VALIDATOR}" >>$ENV_F_PATH
echo "HOST_IDENTITY=${HOST_IDENTITY}" >>$ENV_F_PATH
echo "PROJECT_ENV_TYPE=${PROJECT_ENV_TYPE}" >>$ENV_F_PATH
echo "GAS_WALLET=${GAS_WALLET}" >>$ENV_F_PATH

echo "LS_PROGRAM_VERSION=${LS_PROGRAM_VERSION}" >>$ENV_F_PATH
echo "LS_PROGRAM=${LS_PROGRAM}" >>$ENV_F_PATH
echo "LS_CONFIG=${LS_CONFIG}" >>$ENV_F_PATH
echo "LS_BOT_MOCK_PATH=${LS_BOT_MOCK_PATH}" >>$ENV_F_PATH
echo "PYTH_MOCK_PATH=${PYTH_MOCK_PATH}" >>$ENV_F_PATH
echo "SPL_RECORD=${SPL_RECORD}" >>$ENV_F_PATH
echo "SOL_COLLATERAL_MINT=${SOL_COLLATERAL_MINT}" >>$ENV_F_PATH

echo "DEX_CONFIGS=${DEX_CONFIGS}" >>$ENV_F_PATH
echo "DEX_PROGRAM=${DEX_PROGRAM}" >>$ENV_F_PATH
echo "DEX_PRIMARY_MINT=${DEX_PRIMARY_MINT}" >>$ENV_F_PATH
echo "DEX_PRIMARY_PYTH_FEED=${DEX_PRIMARY_PYTH_FEED}" >>$ENV_F_PATH
echo "DEX_SECONDARY_PYTH_FEED=${DEX_SECONDARY_PYTH_FEED}" >>$ENV_F_PATH
echo "DEX_WHIRLPOOL_ACCOUNT=${DEX_WHIRLPOOL_ACCOUNT}" >>$ENV_F_PATH
echo "DEX_WHIRLPOOL_PROGRAM=${DEX_WHIRLPOOL_PROGRAM}" >>$ENV_F_PATH
