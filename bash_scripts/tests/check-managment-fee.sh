#!/bin/bash
set -e
export PATH=/root/.cargo/bin:/home/sol/.local/share/solana/install/active_release/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin

PRICE_INCREASE=0.1
SLEEP=10
AUTHORITY=/home/sol/user_1.json

# get state info
INFO=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    --verbose \
    info \
    --state $(cat /home/sol/leveraged_staking_address) \
)
TXT_SUPPLTY=$(echo "$INFO" | sed -rn '/^ExchangeRate.*/ {n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
POOL_VALUE=$(echo "$INFO" | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
TXT_SUPPLTY_PREV=$(echo "$INFO" | sed -rn '/^ProfitCalculator.*/ {n;n;n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
POOL_VALUE_PREV=$(echo "$INFO" | sed -rn '/^ProfitCalculator.*/ {n;n;n;n;n;n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
PROFIT_WALLET=$(echo "$INFO" | sed -rn 's/\s+profit_wallet: (\S+),.*/\1/p')
WSOL_WALLET=$(echo "$INFO" | sed -rn 's/^spl_token_sol_wallet: (\S+)\s*/\1/p')
PROFIT=$(spl-token balance --address $PROFIT_WALLET)
LTV=$(echo "$INFO" | sed -rn '/\s+max_observed_ltv.*/ {n; s/\s+(\S+),.*/\1/p'})
FEE=$(echo "$INFO" | sed -rn '/.*profit_percent.*/ {n; s/\s+(\S+),.*/\1/p'})
SOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/sol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
STSOL_USD=$(/home/sol/fake-pyth -u $(cat /home/sol/network) -a /home/sol/identity.json -o $(solana address -k /home/sol/spl_record-keypair.json) show-price --price-key $(cat /home/sol/stsol_price_addr) | sed -rn 's/price: \(([[:digit:]]+).*x\s([[:digit:]]+)\^(.*)/\1*\2**\3/p')
SOL_USD=$(python3 -c "print($SOL_USD)")
STSOL_USD=$(python3 -c "print($STSOL_USD)")

echo "$TXT_SUPPLTY $POOL_VALUE $TXT_SUPPLTY_PREV $POOL_VALUE_PREV $SOL_USD $STSOL_USD $PREV_PROFIT $FEE $LTV $PROFIT_WALLET $PROFIT $WSOL_WALLET"

# calc prices
# TXT_SOL=$(python3 -c "print($POOL_VALUE / $TXT_SUPPLTY)")
# TXT_SOL_PREV=$(python3 -c "print($POOL_VALUE_PREV / $TXT_SUPPLTY_PREV)")
POOL_VALUE_ADD=$(python3 -c "print(($POOL_VALUE_PREV / $TXT_SUPPLTY_PREV * (1 + $PRICE_INCREASE * (1 - $LTV)) - $POOL_VALUE / $TXT_SUPPLTY) * $TXT_SUPPLTY * 10**-9)")
# STSOL_NEW_PRICE=$(python3 -c "print($STSOL_USD * (1 + $PRICE_INCREASE * (1 - $LTV)) / $TXT_SOL * $TXT_SOL_PREV)")
# PROFIT=$(python3 -c "print(int($POOL_VALUE * $FEE * $PRICE_INCREASE))")

echo "$POOL_VALUE_ADD"

# /home/sol/fake-pyth -o $(solana address -k /home/sol/spl_record-keypair.json) -u $(cat /home/sol/network) -a /home/sol/identity.json init-accounts \
# 	--price $(cat /home/sol/stsol_price_addr) \
# 	--reference-price Bt1hEbY62aMriY1SyQqbeZbm8VmSbQVGBFzSzMuVNWzN \
# 	--product $(cat /home/sol/stsol_product_addr) \
# 	--reference-product 9mpaSy5ocwPvoaxWZc4S8MhUUeUKmmFqymBJTfY6CJ6o \
# 	--reference-url http://api.mainnet-beta.solana.com \
# 	--set-price $STSOL_NEW_PRICE

spl-token transfer So11111111111111111111111111111111111111112 $POOL_VALUE_ADD $WSOL_WALLET
sleep $SLEEP

INFO=$(/home/sol/staking-cli \
    -u $(cat /home/sol/network) \
    -k /home/sol/identity.json \
    --program-id $(solana address -k /home/sol/static_keys/leveraged_staking_program.json) \
    --verbose \
    info \
    --state $(cat /home/sol/leveraged_staking_address) \
)
POOL_VALUE_1=$(echo "$INFO" | sed -rn '/^ExchangeRate.*/ {n;n;n;n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
PREV_PROFIT_AMOUNT=$(echo "$INFO" | sed -rn '/^ProfitCalculator.*/ {n;n;n;n;n;n;n;n;n;n;n;n;n; s/\s+([[:digit:]]+),.*/\1/p'})
PROFIT_1=$(spl-token balance --address $PROFIT_WALLET)
MANAGMENT_FEE=$(python3 -c "print(($POOL_VALUE * $PRICE_INCREASE * (1 - $LTV) * $FEE) * 10**-9)")
# PREV_PROFIT=$(echo "$INFO" | sed -rn '/.*prev_profit_amount.*/ {n; s/\s+([[:digit:]]+),.*/\1/p'})

echo "$POOL_VALUE_1 $PROFIT_1 $MANAGMENT_FEE $PREV_PROFIT_AMOUNT"

python3 -c "print(f'''
{($POOL_VALUE_1 - $POOL_VALUE) * 10**-9}
{$POOL_VALUE_ADD * (1 - $PRICE_INCREASE)}
{$PROFIT_1 - $PROFIT}
{$PROFIT_1 - $PROFIT - $MANAGMENT_FEE}
{$PREV_PROFIT_AMOUNT * 10**-9}
{$MANAGMENT_FEE}
''')"

error=0
# if [[ "True" == $(python3 -c "print($PROFIT_1 - $PROFIT < $MANAGMENT_FEE * 1.1 and $PROFIT_1 > $PROFIT)") ]]; then
if [[ "True" == $(python3 -c "print($PREV_PROFIT_AMOUNT * 10**-9 < $MANAGMENT_FEE * 1.11)") ]]; then
    echo "check management fee: Passed"
else
    echo "check management fee: Failed"
    ((error+=1))
fi

exit $error