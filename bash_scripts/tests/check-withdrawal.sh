#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

SLEEP=10
AUTHORITY=/home/sol/user_1.json

WSOL_WALLET=$(spl-token address -v --token So11111111111111111111111111111111111111112 --owner $AUTHORITY | sed -rn 's/Associated token address: (.*)$/\1/p')
WSOL_AMOUNT=$(spl-token balance So11111111111111111111111111111111111111112 --owner $AUTHORITY 2> /dev/null)
TXTSOL_MINT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\s*(\S+)$/\1/p')
TXTSOL_WALLET=$(spl-token address -v --token $TXTSOL_MINT --owner $AUTHORITY | sed -rn 's/Associated token address: (.*)$/\1/p')
TXTSOL_AMOUNT=$(spl-token balance $TXTSOL_MINT --owner $AUTHORITY 2> /dev/null)
TXTSOL_SUPPLY=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
TXTSOL_POOL_VALUE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
TXTSOL_SOL="($TXTSOL_POOL_VALUE / $TXTSOL_SUPPLY)"
# TXTSOL_AMOUNT=$(spl-token balance $(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\W+(\w+)/\1/p') --owner $AUTHORITY 2> /dev/null)

if [ -z "$TXTSOL_AMOUNT" ]; then
    echo "txtSOL amount = 0"
    exit
fi

if [[ "$TXTSOL_SUPPLY" -eq 0 ]]
then
    TXTSOL_SOL=1
fi

TXTSOL_AMOUNT_WITHDRAWAL=$(python3 -c "print(int($TXTSOL_AMOUNT*10**9))")

# setup withdraw TXTSOL_AMOUNT_WITHDRAWAL txtSOL
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    setup-withdraw \
    -a $TXTSOL_AMOUNT_WITHDRAWAL \
    --state $(cat /home/sol/leveraged_staking_address)

TXTSOL_AMOUNT_1=$(spl-token balance $(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\W+(\w+)/\1/p') --owner $AUTHORITY 2> /dev/null)
WSOL_TARGET_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k $AUTHORITY --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) withdraw-queue-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/\s*target_sol_wallet: (.*),/\1/p')
TXTSOL_REFUND_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k $AUTHORITY --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) withdraw-queue-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/\s*refund_txt_wallet: (.*),/\1/p')
TXTSOL_LS_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_wallet:\s*(\S+)$/\1/p')
WSOL_LS_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/spl_token_sol_wallet:\s*(\S+)$/\1/p')
TXTSOL_LS_BALANCE=$(spl-token balance --address $TXTSOL_LS_WALLET 2> /dev/null)
WSOL_LS_BALANCE=$(spl-token balance --address $WSOL_LS_WALLET 2> /dev/null)
LTV_HIGH=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_high: Decimal.\n\W+(.+),/\1/p; D}')
LTV_LOW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_low: Decimal.\n\W+(.+),/\1/p; D}')

WSOL_NEED_FOR_WITHDRAWAL=$(python3 -c "print($TXTSOL_LS_BALANCE * $TXTSOL_SOL)")

# wait for money
COUNT=0
while [ $COUNT -lt 3 ] ; do
    sleep $SLEEP
    TXTSOL_SUPPLY_1=$(/home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k /home/sol/identity.json \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        --verbose \
        info \
        --state $(cat /home/sol/leveraged_staking_address) | \
            sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
    TXTSOL_POOL_VALUE_1=$(/home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k /home/sol/identity.json \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        --verbose \
        info \
        --state $(cat /home/sol/leveraged_staking_address) | \
            sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
    TXTSOL_SOL_1="($TXTSOL_POOL_VALUE_1 / $TXTSOL_SUPPLY_1)"
    WSOL_NEED_FOR_WITHDRAWAL=$(python3 -c "print($TXTSOL_LS_BALANCE * $TXTSOL_SOL_1)")
    WSOL_LS_BALANCE=$(spl-token balance --address $WSOL_LS_WALLET 2> /dev/null)
    LOAN_1=$(/home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k /home/sol/identity.json \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        obligation-info \
        --state $(cat /home/sol/leveraged_staking_address) | \
            sed -rn '/deposited_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
    BORROW_1=$(/home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k /home/sol/identity.json \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        obligation-info \
        --state $(cat /home/sol/leveraged_staking_address) | \
            sed -rn '/borrowed_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
    LTV=$(python3 -c "print(($BORROW_1) / ($LOAN_1))")

    python3 -c "print($TXTSOL_LS_BALANCE * $TXTSOL_SOL_1, $WSOL_LS_BALANCE, $LTV, $COUNT)"

    if [[ $WSOL_NEED_FOR_WITHDRAWAL < $WSOL_LS_BALANCE && $LTV_HIGH > $LTV && $LTV > $LTV_LOW ]]
    then
        ((COUNT+=1))
    else
        COUNT=0
    fi
done

sleep $SLEEP

# claim withdrawal
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    claim-withdraw \
    --state $(cat /home/sol/leveraged_staking_address)

# get wSOL amount
WSOL_AMOUNT_1=$(spl-token balance So11111111111111111111111111111111111111112 --owner $AUTHORITY 2> /dev/null)
# TXTSOL_SUPPLY_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
# TXTSOL_POOL_VALUE_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
# TXTSOL_SOL_1="($TXTSOL_POOL_VALUE_1 / $TXTSOL_SUPPLY_1)"


if [ -z $WSOL_AMOUNT ]; then
    WSOL_AMOUNT=0
fi

if [ -z $WSOL_AMOUNT_1 ]; then
    WSOL_AMOUNT_1=0
fi

if [ -z $TXTSOL_AMOUNT_1 ]; then
    TXTSOL_AMOUNT_1=0
fi

echo "'$WSOL_TARGET_WALLET'"
echo "'$WSOL_WALLET'"
echo "'$TXTSOL_REFUND_WALLET'"
echo "'$TXTSOL_WALLET'"
# print debug info
python3 -c "print(f'''
$TXTSOL_AMOUNT
$TXTSOL_AMOUNT_1
$WSOL_TARGET_WALLET
$WSOL_WALLET
$TXTSOL_REFUND_WALLET
$TXTSOL_WALLET
$WSOL_AMOUNT
$WSOL_AMOUNT_1
{$TXTSOL_SOL}
{$TXTSOL_SOL_1}
{$TXTSOL_SOL_1 / $TXTSOL_SOL - 1}
''')"

if [[ "True" == $(python3 -c "print(abs($TXTSOL_SOL_1/$TXTSOL_SOL - 1) < 10**-1)") ]]; then
    echo "check txtSOL price changing: Passed"
else
    echo "check txtSOL price changing: Failed"
    ((error+=1))
fi

if [[ "True" == $(python3 -c "print($TXTSOL_AMOUNT_1 == 0)") ]]; then
    echo "check txtSOL amount: Passed"
else
    echo "check txtSOL amount: Failed"
    ((error+=2))
fi


if [[ "True" == $(python3 -c "print('$WSOL_TARGET_WALLET' == '$WSOL_WALLET')") ]]; then
    echo "check SOL wallet: Passed"
else
    echo "check SOL wallet: Failed"
    ((error+=4))
fi

if [[ "True" == $(python3 -c "print('$TXTSOL_REFUND_WALLET' == '$TXTSOL_WALLET')") ]]; then
    echo "check txtSOL wallet: Passed"
else
    echo "check txtSOL wallet: Failed"
    ((error+=8))
fi

if [[ "True" == $(python3 -c "print(abs(($WSOL_AMOUNT_1 - $WSOL_AMOUNT) 
    - $TXTSOL_AMOUNT * $TXTSOL_SOL_1) < $TXTSOL_AMOUNT / 100 
    and $WSOL_AMOUNT_1 > 0 
    and $TXTSOL_AMOUNT > 0 
    and $TXTSOL_SOL > 0)") ]]
then
    echo "check wSOL amount: Passed"
else
    echo "check wSOL amount: Failed"
    ((error+=16))
fi
python3 -c "print(($WSOL_AMOUNT_1 - $WSOL_AMOUNT), $TXTSOL_AMOUNT * $TXTSOL_SOL_1)"

exit $error