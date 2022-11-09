#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

AMOUNT=0.1
SLEEP=5
AUTHORITY=/home/sol/user_1.json


# print versions
/home/sol/staking-cli -V
/home/sol/monitor -V
/home/sol/lsbot -V
/home/sol/dex_connector/dex-connector -V
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    --verbose \
    info \
    --state $(cat /home/sol/leveraged_staking_address) \
    | sed -rn 's/(State format version:.*|Program version:.*|Leveraged staking state address:.*)/\1/p' 
/home/sol/dex_connector/dex-connector \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k/home/sol/dex_connector/dex_connector-keypair.json) \
    -M $(solana address -k /home/sol/identity.json) \
    pair \
    --mint-a $(sed -rn "s/\[([[:alnum:]]+),.*/\1/p" /home/sol/dex_connector/dex-configs.yml) \
    --mint-b $(sed -rn "s/.*,\s*([[:alnum:]]+)]:/\1/p" /home/sol/dex_connector/dex-configs.yml) \
    | jq -r '"DC state version: \(.version)\nDC program version: \(.program_version)"'

if [ $(solana balance -k $AUTHORITY | sed -rn 's/^([[:digit:]]+).*/\1/p') -lt 10 ]
then
	solana airdrop 1000 -k $AUTHORITY
fi

# unwrap wSOL
WSOL_ACCOUNT=$(spl-token accounts --owner $AUTHORITY -v | \
        sed -rn 's/^So11111111111111111111111111111111111111112\W+(\w+).*/\1/p')    
if [ ! -z $WSOL_ACCOUNT ]; then
    spl-token unwrap $WSOL_ACCOUNT $AUTHORITY
fi

# if [[ $(spl-token accounts So11111111111111111111111111111111111111112 --owner $AUTHORITY) != "None" ]]
# then
#     spl-token \
#         unwrap $(spl-token accounts --owner $AUTHORITY -v | \
#             sed -rn 's/^So11111111111111111111111111111111111111112\W+(\w+).*/\1/p') \
#         $AUTHORITY
# fi

# wrap 10 SOL
spl-token wrap 10 $AUTHORITY

DEPOSIT_COMMISSION_PARAM=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/deposit_fee: Decimal.\n\W+(\S+),/\1/p; D}')
SOL_AMOUNT=$(spl-token accounts So11111111111111111111111111111111111111112 --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
# LOAN=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/deposited_value: Decimal.*\n\W+([[:digit:]]+),/\1*10**-18/p; D}')
LOAN=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/deposited_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
BORROW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/borrowed_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
TXTSOL_AMOUNT=$(spl-token accounts $(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\W+(\w+)/\1/p') --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
# TXTSOL_MINT=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\s*(\S+)$/\1/p')
TXTSOL_SUPPLY=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
TXTSOL_POOL_VALUE=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
TXTSOL_SOL="($TXTSOL_POOL_VALUE / $TXTSOL_SUPPLY)"
LTV_HIGH=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_high: Decimal.\n\W+(.+),/\1/p; D}')
LTV_LOW=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N; s/\s+ltv_low: Decimal.\n\W+(.+),/\1/p; D}')
# STSOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/stsol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
SOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/sol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
# STSOL_SOL="(($STSOL_USD) / ($SOL_USD))"

if [[ "$TXTSOL_SUPPLY" -eq 0 ]]
then
    TXTSOL_SOL=1
fi

if [[ -z "$TXTSOL_AMOUNT" ]]
then
    TXTSOL_AMOUNT=0
fi

AMOUNT_DEPOSIT=$(python3 -c "print(int($AMOUNT*10**9))")

# deposit AMOUNT SOL
/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k $AUTHORITY \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    deposit \
    -a $AMOUNT_DEPOSIT \
    --state $(cat /home/sol/leveraged_staking_address) 

# wait for processing
COUNT=0
while [ $COUNT -lt 2 ]; do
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
    echo "$LTV_HIGH $LTV $LTV_LOW $COUNT"
    
    if [[ $LTV_HIGH > $LTV && $LTV > $LTV_LOW ]]; then
        ((COUNT+=1))
    else
        COUNT=0
    fi
done

SOL_AMOUNT_1=$(spl-token accounts So11111111111111111111111111111111111111112 --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
TXTSOL_AMOUNT_1=$(spl-token accounts $(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn 's/txt_sol_mint:\W+(\w+)/\1/p') --owner $AUTHORITY | sed -rn '3s/^(\S+).*/\1/p')
LOAN_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/deposited_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
BORROW_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) obligation-info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/borrowed_value/ {n; s/\s+([[:digit:]]+),/\1*10**-18/p}')
TXTSOL_SUPPLY_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '{N;N;N; s/ExchangeRate.*\n.*\n\s+txt_sol_supply.*\n\s+(.*),/\1/p;}')
TXTSOL_POOL_VALUE_1=$(/home/sol/staking-cli -u $(cat /home/sol/network) -k /home/sol/identity.json --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) --verbose info --state $(cat /home/sol/leveraged_staking_address) | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;N; s/.*pool_value.*\n(.*),/\1/p;d;}')
TXTSOL_SOL_1="($TXTSOL_POOL_VALUE_1 / $TXTSOL_SUPPLY_1)"

if [[ -z "$TXTSOL_AMOUNT_1" ]]
then
    TXTSOL_AMOUNT_1=0
fi

# print debug info
python3 -c "print(f'''
{$SOL_AMOUNT},
{$SOL_AMOUNT_1},
{$TXTSOL_AMOUNT},
{$TXTSOL_AMOUNT_1},
{$LOAN},
{$LOAN_1},
{$BORROW_1},
{$TXTSOL_SOL},
{$TXTSOL_SOL_1},
{$DEPOSIT_COMMISSION_PARAM},
{$LTV_HIGH},
{$LTV_LOW},
{$SOL_USD},
{$TXTSOL_SOL_1 / $TXTSOL_SOL - 1},
''')"

error=0
if [[ "True" == $(python3 -c "print(abs($TXTSOL_SOL_1/$TXTSOL_SOL - 1) < 10**-1)") ]]; then
    echo "check txtSOL price changing: Passed"
else
    echo "check txtSOL price changing: Failed"
    ((error+=1))
fi

if [[ "True" == $(python3 -c "print(abs(($SOL_AMOUNT - $SOL_AMOUNT_1) - $AMOUNT) < 10**-9)") ]]; then
    echo "check SOL amount: Passed"
else
    echo "check SOL amount: Failed"
    ((error+=2))
fi

if [[ "True" == $(python3 -c  "print(abs(($TXTSOL_AMOUNT_1 - $TXTSOL_AMOUNT) 
    - $AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) / $TXTSOL_SOL) 
    < 10**-7 and ($TXTSOL_AMOUNT_1 - $TXTSOL_AMOUNT) > 0)") ]]
then
    echo "check txtSOL amount: Passed"
else
    echo "check txtSOL amount: Failed"
    ((error+=4))
fi

if [[ "True" == $(python3 -c "print($LTV_HIGH > ($BORROW_1) / ($LOAN_1) > $LTV_LOW)") ]]; then
    echo "check LTV health: Passed"
else
    echo "check LTV health: Failed"
    ((error+=8))
fi

if [[ "True" == $(python3 -c "print(($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD 
    / (1 - $LTV_HIGH - 0.1)) 
    > ($LOAN_1 - $LOAN) 
    > ($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD / (1 - $LTV_LOW + 0.1)))") ]]
then
    echo "check LTV increase: Passed"
else
    echo "check LTV increase: Failed"
    ((error+=16))
fi

python3 -c "print(($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD / (1 - $LTV_HIGH)), ($LOAN_1 - $LOAN), ($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD / (1 - $LTV_LOW)))"
# python3 -c "print(($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD / (1 - $LTV_HIGH - 0.1)), ($LOAN_1 - $LOAN), ($AMOUNT * (1 - $DEPOSIT_COMMISSION_PARAM) * $SOL_USD / (1 - $LTV_LOW + 0.1)))"

exit $error