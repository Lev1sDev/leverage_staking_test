#!/bin/bash

export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

AMOUNT=0.1
SLEEP=5
AUTHORITY=/home/sol/user_1.json

# add --without-dex-con
if ! grep -Fq -e --without-dex-con /home/sol/lsbot.sh
then
    cp -fb /home/sol/lsbot.sh /home/sol/lsbot.sh
    sed -ri 's%(/home/sol/lsbot .*)%\1 --without-dex-con%' /home/sol/lsbot.sh
    sudo systemctl restart lsbot
fi

if [[ "$(solana balance -k $AUTHORITY | sed -rn 's/^([[:digit:]]+).*/\1/p')" -lt 10 ]]
then
	solana airdrop 1000 -k $AUTHORITY
fi

# unwrap wSOL
WSOL_ACCOUNT=$(spl-token accounts --owner $AUTHORITY -v | \
        sed -rn 's/^So11111111111111111111111111111111111111112\W+(\w+).*/\1/p')    
if [ ! -z $WSOL_ACCOUNT ]; then
    spl-token unwrap $WSOL_ACCOUNT $AUTHORITY
fi

# wrap 10 SOL
spl-token wrap 10 $AUTHORITY

WSOL=$(sed -rn "s/\[([[:alnum:]]+),.*/\1/p" /home/sol/dex_connector/dex-configs.yml)
STSOL=$(sed -rn "s/.*,\s*([[:alnum:]]+)]:/\1/p" /home/sol/dex_connector/dex-configs.yml)
STSOL_LS_WALLET=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/\bst_sol_wallet\b: (\S+)$/\1/p')

echo "$STSOL_LS_WALLET"

# DEPOSIT_COMMISSION_PARAM=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/deposit_fee: Decimal.\n\W+(\S+),/\1/p; D}')
# SOL_AMOUNT=$(spl-token accounts So11111111111111111111111111111111111111112 --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
# # LOAN=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/deposited_value: Decimal.*\n\W+([[:digit:]]+),/\1*10**-18/p; D}')
# LOAN=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/deposited_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
# BORROW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/borrowed_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
# TXTSOL_AMOUNT=$(spl-token accounts $(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\W+(\w+)/\1/p') --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
# # TXTSOL_MINT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\s*(\S+)$/\1/p')
# TXTSOL_SUPPLY=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
# TXTSOL_POOL_VALUE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
# TXTSOL_SOL="($TXTSOL_POOL_VALUE / $TXTSOL_SUPPLY)"
# LTV_HIGH=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_high: Decimal.\n\W+(.+),/\1/p; D}')
# LTV_LOW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_low: Decimal.\n\W+(.+),/\1/p; D}')
# # STSOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/stsol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
# SOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/sol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
# # STSOL_SOL="(($STSOL_USD) / ($SOL_USD))"

# if [[ "$TXTSOL_SUPPLY" -eq 0 ]]
# then
#     TXTSOL_SOL=1
# fi

# if [[ -z "$TXTSOL_AMOUNT" ]]
# then
#     TXTSOL_AMOUNT=0
# fi

AMOUNT_DEPOSIT=$(python3 -c "print(int($AMOUNT*10**9))")

echo "$AMOUNT_DEPOSIT"

# deposit AMOUNT SOL
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    deposit \
    -a $AMOUNT_DEPOSIT \
    --state $(cat /home/sol/leveraged_staking_address) 

sleep $SLEEP

TXTSOL_MINT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\s*(\S+)$/\1/p')
TXTSOL_AMOUNT=$(spl-token balance $TXTSOL_MINT --owner $AUTHORITY 2> /dev/null)

TXTSOL_AMOUNT_WITHDRAWAL=$(python3 -c "print(int($TXTSOL_AMOUNT*10**9))")
echo "$TXTSOL_AMOUNT_WITHDRAWAL"

# setup withdraw TXTSOL_AMOUNT_WITHDRAWAL txtSOL
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    setup-withdraw \
    -a $TXTSOL_AMOUNT_WITHDRAWAL \
    --state $(cat /home/sol/leveraged_staking_address)

sleep $SLEEP

# get swap queue
QUEUE=$(/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --whirlpool-program-id $(solana address -k /home/sol/dex_connector/whirlpool-keypair.json) \
    --program-id $(solana address -k /home/sol/dex_connector/dex_connector-keypair.json) \
    swap-queue \
    -S $STSOL \
    -T $WSOL)

echo "$QUEUE"

REMAINING_AMOUNT=$(echo "$QUEUE" | sed -rn 's/.*"remaining_amount":([[:digit:]]+),.*/\1/p')
echo "$REMAINING_AMOUNT"

error=0
# check dex-con queue
if [[ "[]" != $QUEUE ]]; then
    echo "check dex-con queue: Passed"
else
    echo "check dex-con queue: Failed"
    ((error+=1))
fi

sudo systemctl stop lsbot

REBALANCE_STATE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/Rebalance state: (\S+).*$/\1/p')
echo "$REBALANCE_STATE"

# check AwaitSwap state
if [[ "AwaitSwap" == $REBALANCE_STATE || "AwaitSwapForWithdraw" == $REBALANCE_STATE ]]; then
    echo "check rebalance state AwaitSwap: Passed"
else
    echo "check rebalance state AwaitSwap: Failed"
    ((error+=2))
fi

# wron authority for canceling
ERROR=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    cancel-swap \
    --state $(cat /home/sol/leveraged_staking_address) \
    2>&1 \
    | grep error)

if [[ -n $ERROR ]]; then
    echo "check wrong authority: Passed"
else
    echo "check wrong authority: Failed"
    ((error+=4))
fi

# cancel swap
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    cancel-swap \
    --state $(cat /home/sol/leveraged_staking_address)

sleep $SLEEP

STSOL_LS_BALANCE=$(spl-token balance --address $STSOL_LS_WALLET 2> /dev/null)
echo "$STSOL_LS_BALANCE"

# check returned amount
if [[ "True" == $(python3 -c "print(abs($REMAINING_AMOUNT * 10**-9 - $STSOL_LS_BALANCE) < 10**-9)") ]]; then
    echo "check returned amount: Passed"
else
    echo "check returned amount: Failed"
    ((error+=8))
fi

REBALANCE_STATE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/Rebalance state: (\S+).*$/\1/p')
echo "$REBALANCE_STATE"

sudo systemctl start lsbot

# check NeedSwap state
if [[ "NeedSwap" == $REBALANCE_STATE || "NeedSwapForWithdraw" == $REBALANCE_STATE ]]; then
    echo "check rebalance state NeedSwap: Passed"
else
    echo "check rebalance state NeedSwap: Failed"
    ((error+=16))
fi

# remove --without-dex-con
if grep -Fq -e --without-dex-con /home/sol/lsbot.sh
then
    sed -ri 's/--without-dex-con//' /home/sol/lsbot.sh
    sudo systemctl restart lsbot
fi

# wait for processing
COUNT=0
while [ $COUNT -lt 4 ]; do
    sleep $SLEEP

    RESULT=$(/home/sol/staking-cli \
        -u $(cat /home/sol/network) \
        -k /home/sol/identity.json \
        --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
        --verbose \
        info \
        --state $(cat /home/sol/leveraged_staking_address) \
        | grep "Rebalance state: Active")

    if [[ -n $RESULT ]]; then
        ((COUNT+=1))
    else
        COUNT=0
    fi
done

# claim wsol
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    claim-withdraw \
    --state $(cat /home/sol/leveraged_staking_address)

exit $error