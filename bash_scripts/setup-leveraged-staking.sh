#!/bin/bash

VALIDATOR="http://at-own-validator-05.tt-int.net:8899"
USER_KEYPAIR=/home/sol/identity.json
ORACLE_KEYPAIR="/home/sol/spl_record-keypair.json"
SOLEND_SO="/home/sol/spl_token_lending.so"
SOLEND_PROGRAM_ID="/home/sol/static_keys/solend_program_key.json"
LEVERAGED_STAKING_SO="/home/sol/leveraged_staking_0*"
LEVERAGED_STAKING_ID="/home/sol/static_keys/leveraged_staking_program.json"
ADMIN_KEYPAIR="/home/sol/static_keys/admin_authority.json"
SOLANA_BALANCE=$(solana balance | awk '{print $1}')

echo "Add path to rust and solana"
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

if [[ ! -f "$USER_KEYPAIR" ]]; then
echo "Create identity"
solana-keygen new -o $USER_KEYPAIR --no-passphrase
fi

echo "Set solana config"
solana config set --url $VALIDATOR --keypair $USER_KEYPAIR

if [[ ! -f "$ADMIN_KEYPAIR" ]]; then
echo "Create admin keypair"
solana-keygen new -o $ADMIN_KEYPAIR --no-passphrase
fi

echo "Solana balance equals $(solana balance)"
if [[ $(echo "$(solana balance | awk '{print $1}') <= 10" | bc) -eq 1 ]]; then
echo "Drop sol"
solana airdrop 10 2>&1
fi

echo "Deploy solend mock"
solana program deploy $SOLEND_SO --program-id $SOLEND_PROGRAM_ID 2>&1

echo "Solana balance equals $(solana balance)"
if [[ $(echo "$(solana balance | awk '{print $1}') <= 10" | bc) -eq 1 ]]; then
echo "Drop sol"
solana airdrop 10 2>&1
fi

echo "Deploy leveraged staking"
solana program deploy $LEVERAGED_STAKING_SO --program-id $LEVERAGED_STAKING_ID 2>&1
echo "Solana balance equals $(solana balance)"

echo "Init test environments"
/home/sol/setup-test-env.sh 2>&1

echo "Init leveraged staking contract"
INIT=$(/home/sol/staking-cli -k $USER_KEYPAIR -u $SOLANA_CLUSTER --program-id $(solana-keygen pubkey static_keys/leveraged_staking_program.json) init --config /home/sol/leveraged_staking_cli_config.toml)
LEVERAGED_STAKING_ADDRESS=$(echo $INIT | sed -r 's/.*Created leveraged staking instance: ([[:alnum:]]*).*/\1/')
echo $LEVERAGED_STAKING_ADDRESS > /home/sol/leveraged_staking_address

echo "Restart fake-pyth"
sudo systemctl restart fake-pyth
