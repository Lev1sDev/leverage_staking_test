#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

AMOUNT=0.2
SINGLE_SWAP_VOL=100000000

# backup config file
# cp -fb /home/sol/dex_connector/dex-configs.yml /home/sol/dex_connector/dex-configs.yml

# change dex-config.yml
# sed -i \
#     -e "s/single_swap_vol: .*/single_swap_vol: $SINGLE_SWAP_VOL/" \
#     -e "s/slots_to_relax: .*/slots_to_relax: 1/" \
#     /home/sol/dex_connector/dex-configs.yml

WSOL=$(sed -rn "s/\[([[:alnum:]]+),.*/\1/p" /home/sol/dex_connector/dex-configs.yml)
STSOL=$(sed -rn "s/.*,\s*([[:alnum:]]+)]:/\1/p" /home/sol/dex_connector/dex-configs.yml)

# setup dex-connector
/home/sol/dex_connector/dex-connector \
    -k /home/sol/identity.json \
    -u $(cat /home/sol/network) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    set-swap-params \
    -A $STSOL \
    -B $WSOL \
    -c /home/sol/dex_connector/dex-configs.yml

# get primary token balance
PRIMARY_BALANCE=$(spl-token balance $STSOL)

AMOUNT_SWAP=$(python3 -c "print(int($AMOUNT * 10**9))")

# setup swap
/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    setup-swap \
    -S $STSOL \
    -T $WSOL \
    -i 10 \
    -a $AMOUNT_SWAP

# get primary token balance
PRIMARY_BALANCE_1=$(spl-token balance $STSOL)

# check primary token
if [[ "True" == $(python3 -c "print(abs($PRIMARY_BALANCE - $PRIMARY_BALANCE_1 - $AMOUNT) < 10**-9)") ]]
then
    echo "check primary token: Passed"
else
    echo "check primary token: Failed"
    ((error+=1))
    python3 -c "print($PRIMARY_BALANCE - $PRIMARY_BALANCE_1 - $AMOUNT)"
fi

# get swap queue
QUEUE=$(/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    swap-queue \
    -S $STSOL \
    -T $WSOL)

AMOUNT_TO_SWAP=$(echo "$QUEUE" | sed -rn 's/.*"amount_to_swap":([[:digit:]]+),.*/\1/p')
REMAINING_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"remaining_amount":([[:digit:]]+),.*/\1/p')
SWAPPED_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"swapped_amount":([[:digit:]]+),.*/\1/p')

# check init swap params
if [[ $AMOUNT_SWAP -eq $AMOUNT_TO_SWAP \
    && $AMOUNT_SWAP -eq $REMAINING_AMOUNT \
    && 0 -eq $SWAPPED_AMOUNT ]]
then
    echo "check init swap: Passed"
else
    echo "check init swap: Failed"
    ((error+=1))
fi

# process swap
/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    make-swap-progress \
    -S $STSOL \
    -T $WSOL \
    -w $(cat /home/sol/dex_connector/whirlpool_pool_pubkey)

# get swap queue
QUEUE=$(/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    swap-queue \
    -S $STSOL \
    -T $WSOL)

AMOUNT_TO_SWAP=$(echo "$QUEUE" | sed -rn 's/.*"amount_to_swap":([[:digit:]]+),.*/\1/p')
REMAINING_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"remaining_amount":([[:digit:]]+),.*/\1/p')
SWAPPED_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"swapped_amount":([[:digit:]]+),.*/\1/p')

# check progress swap
if [[ "True" == $(python3 -c "print(
    $AMOUNT_SWAP == $AMOUNT_TO_SWAP 
    and $AMOUNT_SWAP - $SINGLE_SWAP_VOL == $REMAINING_AMOUNT 
    and $SINGLE_SWAP_VOL - $SWAPPED_AMOUNT < 10**5)") ]]
then
    echo "check progress swap: Passed"
else
    echo "check progress swap: Failed"
    ((error+=1))
fi

# process swap
/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    make-swap-progress \
    -S $STSOL \
    -T $WSOL \
    -w $(cat /home/sol/dex_connector/whirlpool_pool_pubkey)

# get swap queue
QUEUE=$(/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    swap-queue \
    -S $STSOL \
    -T $WSOL)

AMOUNT_TO_SWAP=$(echo "$QUEUE" | sed -rn 's/.*"amount_to_swap":([[:digit:]]+),.*/\1/p')
REMAINING_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"remaining_amount":([[:digit:]]+),.*/\1/p')
SWAPPED_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"swapped_amount":([[:digit:]]+),.*/\1/p')

# check processed swap
if [[ "True" == $(python3 -c "print(
    $AMOUNT_SWAP == $AMOUNT_TO_SWAP 
    and 0 == $REMAINING_AMOUNT 
    and $SINGLE_SWAP_VOL * 2 - $SWAPPED_AMOUNT < 10**5)") ]]
then
    echo "check processed swap: Passed"
else
    echo "check processed swap: Failed"
    ((error+=1))
fi

# get secondary token balance
SECONDARY_BALANCE=$(spl-token balance $WSOL)

# claim swap
/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    claim-swap \
    -S $STSOL \
    -T $WSOL

# get secondary token balance
SECONDARY_BALANCE_1=$(spl-token balance $WSOL)

# check secondary token
printf "check secondary token: "
if [[ "True" == $(python3 -c "print(abs($SECONDARY_BALANCE_1 - $SECONDARY_BALANCE 
    - $SWAPPED_AMOUNT * 10**-9) < 10**-8)") ]]
then
    echo "check secondary token: Passed"
else
    echo "check secondary token: Failed"
    ((error+=1))
fi
python3 -c "print($SECONDARY_BALANCE_1 - $SECONDARY_BALANCE - $SWAPPED_AMOUNT * 10**-9)"
