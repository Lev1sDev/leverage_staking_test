#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

SLEEP=5
AUTHORITY=(/home/sol/user_0.json /home/sol/user_1.json /home/sol/user_2.json /home/sol/user_3.json /home/sol/user_4.json /home/sol/user_5.json /home/sol/user_6.json)
AMOUNT=(30000000 300000000 20000000 200000000 10000000 100000000 40000000)
CLEAR_AUTHORITY=(/home/sol/user_1.json /home/sol/user_3.json /home/sol/user_5.json /home/sol/user_6.json)

TXTSOL_MINT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\s*(\S+)$/\1/p')
LTV_HIGH=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_high: Decimal.\n\W+(.+),/\1/p; D}')
LTV_LOW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_low: Decimal.\n\W+(.+),/\1/p; D}')

# add --auto-claim-threshold to lsbot params
if ! grep -Fq -e --auto-claim-threshold /home/sol/lsbot.sh
then
    cp -fb /home/sol/lsbot.sh /home/sol/lsbot.sh
    sed -ri 's%(/home/sol/lsbot .*)%\1 --auto-claim-threshold 1%' /home/sol/lsbot.sh
    systemctl restart lsbot
fi

# get queue size
QUEUE_SIZE=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    withdraw-queue-info \
    --state $(cat /home/sol/leveraged_staking_address) \
    | sed -rn 's/Withdraw queue \(([[:digit:]]+)\):/\1/p')

if [[ ! $QUEUE_SIZE -eq 0 ]]; then
    echo "the queue is not empty"
    exit 1
fi

# deposit/withdraw loop
for a in ${!AUTHORITY[@]}; do

    # create wallet if not exists
    if [ ! -f ${AUTHORITY[$a]} ]; then
        solana-keygen new --no-bip39-passphrase -o ${AUTHORITY[$a]}
        chmod a+r ${AUTHORITY[$a]}
    fi

    # airdrop 2 SOL
    solana airdrop 2 ${AUTHORITY[$a]}

    # unwrap wSOL
    WSOL_ACCOUNT=$(spl-token accounts --owner ${AUTHORITY[$a]} -v | \
            sed -rn 's/^So11111111111111111111111111111111111111112\W+(\w+).*/\1/p')    
    if [ ! -z $WSOL_ACCOUNT ]; then
        spl-token unwrap $WSOL_ACCOUNT ${AUTHORITY[$a]}
    fi

    # wrap 1 SOL
    spl-token wrap 1 ${AUTHORITY[$a]}

    # deposit SOL
    /home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k ${AUTHORITY[$a]} \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        deposit \
        -a ${AMOUNT[$a]} \
        --state $(cat /home/sol/leveraged_staking_address)

    TXTSOL_AMOUNT=$(spl-token balance $TXTSOL_MINT --owner ${AUTHORITY[$a]} 2> /dev/null)
    TXTSOL_AMOUNT_WITHDRAWAL[$a]=$(python3 -c "print(int($TXTSOL_AMOUNT*10**9))")

    if [ $a -lt 6 ]; then
        # withdraw TXTSOL_AMOUNT_WITHDRAWAL txtSOL(Lamports)
        /home/sol/staking-cli \
            -u $(cat /home/sol/network) \
            -k ${AUTHORITY[$a]} \
            --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
            setup-withdraw \
            -a ${TXTSOL_AMOUNT_WITHDRAWAL[$a]} \
            --state $(cat /home/sol/leveraged_staking_address)
    fi
done

# get queue size
QUEUE_SIZE=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    withdraw-queue-info \
    --state $(cat /home/sol/leveraged_staking_address) \
    | sed -rn 's/Withdraw queue \(([[:digit:]]+)\):/\1/p')

if [[ $QUEUE_SIZE -eq 6 ]]; then
    echo "check queue max length: Passed"
else
    echo "check queue max length: Failed"
    ((error+=1))
fi

# TXTSOL_AMOUNT=$(spl-token balance $TXTSOL_MINT --owner $AUTHORITY 2> /dev/null)
# TXTSOL_AMOUNT_WITHDRAWAL=$(python3 -c "print(int($TXTSOL_AMOUNT*10**9))")

# withdraw last deposit txtSOL
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k ${AUTHORITY[6]} \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    setup-withdraw \
    -a ${TXTSOL_AMOUNT_WITHDRAWAL[6]} \
    --state $(cat /home/sol/leveraged_staking_address)

# wait for lsbot auto claim
sleep $SLEEP

# wait for processing
COUNT=0
while [ $COUNT -lt 3 ]; do
    sleep $SLEEP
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
    echo "$LTV_HIGH $LTV $LTV_LOW"

    if [[ $LTV_HIGH > $LTV && $LTV > $LTV_LOW ]]; then
        ((COUNT+=1))
    fi
done

# get queue params
QUEUE=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    withdraw-queue-info \
    --state $(cat /home/sol/leveraged_staking_address))

echo "$QUEUE"

# get queue size
QUEUE_SIZE_1=$(echo "$QUEUE" | sed -rn 's/Withdraw queue \(([[:digit:]]+)\):/\1/p')

if [[ $QUEUE_SIZE_1 -eq 4 ]]; then
    echo "check queue auto claim size: Passed"
else
    echo "check queue auto claim size: Failed"
    ((error+=2))
fi

# get queue request 0
QUEUE_REQUEST_0=$(echo "$QUEUE" | \
    sed -rn '/Withdraw request #0:/ {n;n;n;n;n;n;n;N; s/.*amount: TxtLamports\(.*\n\s*([[:digit:]]+).*/\1/p}')

# get queue request 1
QUEUE_REQUEST_1=$(echo "$QUEUE" | \
    sed -rn '/Withdraw request #1:/ {n;n;n;n;n;n;n;N; s/.*amount: TxtLamports\(.*\n\s*([[:digit:]]+).*/\1/p}')

# get queue request 2
QUEUE_REQUEST_2=$(echo "$QUEUE" | \
    sed -rn '/Withdraw request #2:/ {n;n;n;n;n;n;n;N; s/.*amount: TxtLamports\(.*\n\s*([[:digit:]]+).*/\1/p}')

if [[ $QUEUE_REQUEST_0 -eq ${TXTSOL_AMOUNT_WITHDRAWAL[1]} \
    && $QUEUE_REQUEST_1 -eq ${TXTSOL_AMOUNT_WITHDRAWAL[3]} \
    && $QUEUE_REQUEST_2 -eq ${TXTSOL_AMOUNT_WITHDRAWAL[5]} ]]
then
    echo "check correct requests: Passed"
else
    echo "check correct requests: Passed"
    ((error+=4))
fi

# clean the queue
for a in ${CLEAR_AUTHORITY[*]}; do
    /home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k $a \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        claim-withdraw \
        --state $(cat /home/sol/leveraged_staking_address)
done

# get queue size
QUEUE_SIZE=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    withdraw-queue-info \
    --state $(cat /home/sol/leveraged_staking_address) \
    | sed -rn 's/Withdraw queue \(([[:digit:]]+)\):/\1/p')

if [[ $QUEUE_SIZE -eq 0 ]]; then
    echo "check empty queue: Passed"
else
    echo "check empty queue: Failed"
    ((error+=1))
fi

exit $error
