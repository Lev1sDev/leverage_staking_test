#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

SLEEP=15
MIN_SOL=0.00005
AMOUNT_REFILL=0.05
GAS_WALLET_PATH=/home/sol/static_keys/gas_wallet.json

# GAS_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/\s*gas_wallet: (\S+),/\1/p')
GAS_REFILL_RATE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s*allowed_transfer_rate: Decimal.*\n\s+(\S+),.*/\1/p; D}')
GAS_REFILL_SLOT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/\s*last_transfer_slot: (\S+),/\1/p')
GAS_WALLET_BALANCE=$(solana balance -k $GAS_WALLET_PATH | sed -rn 's/(\S+).*/\1/p')
GAS_TRANSFER_AMOUNT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s*last_transfer_amount: SolLamports.*\n\s+(\S+),.*/\1/p; D}')
CURRENT_SLOT=$(solana slot)
RENT_EXEMPT=$(solana rent system | sed -rn 's/Rent-exempt minimum: (\S+).*/\1/p')

echo "$GAS_WALLET_BALANCE"
echo "$GAS_REFILL_RATE"
echo "$GAS_REFILL_SLOT"
echo "$GAS_TRANSFER_AMOUNT"
echo "$RENT_EXEMPT"

SLOTS_TO_REFILL=$(python3 -c "print(int($GAS_REFILL_SLOT + $AMOUNT_REFILL * 10**9 / $GAS_REFILL_RATE) - $CURRENT_SLOT)")
echo "$SLOTS_TO_REFILL"

python3 -c "print($CURRENT_SLOT + $SLOTS_TO_REFILL)"

if [[ $SLOTS_TO_REFILL -gt 0 ]]; then
    echo "slots to check: $SLOTS_TO_REFILL"
    exit
fi

TRANSFER_AMOUNT=$(python3 -c "print($GAS_WALLET_BALANCE - $MIN_SOL - $RENT_EXEMPT)")

echo "$TRANSFER_AMOUNT"

solana transfer -k $GAS_WALLET_PATH /home/sol/identity.json $TRANSFER_AMOUNT

GAS_WALLET_BALANCE_1=$(solana balance -k $GAS_WALLET_PATH | sed -rn 's/(\S+).*/\1/p')

sleep $SLEEP

GAS_WALLET_BALANCE_2=$(solana balance -k $GAS_WALLET_PATH | sed -rn 's/(\S+).*/\1/p')

echo "$GAS_WALLET_BALANCE_1"
echo "$GAS_WALLET_BALANCE_2"
python3 -c "print($GAS_WALLET_BALANCE_2 - $GAS_WALLET_BALANCE_1)"

error=0

if [[ "True" == $(python3 -c "print($GAS_WALLET_BALANCE_2 - $GAS_WALLET_BALANCE_1 > $AMOUNT_REFILL * 0.999)") ]]
then
    echo "check gas refill: Passed"
else
    echo "check gas refill: Failed"
    ((error+=1))
fi

solana airdrop -k $GAS_WALLET_PATH $AMOUNT_REFILL

exit $error