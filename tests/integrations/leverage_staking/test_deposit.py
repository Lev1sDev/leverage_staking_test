import logging
import time

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client

from config import cfg
from src import entities
from src.helpers import (
    Account,
    PythAccount,
)
from src.leverage_staking import address
from src.leverage_staking.layout import (
    LS_STATE_LAYOUT,
    OBLIGATION_LAYOUT,
)
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit_instruction,
)

logger = logging.getLogger(__name__)


def test_success_deposit(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    main_test_wallet_path: str,
    txt_sol_spl_token_wallet: PublicKey,
    sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
    amount: float,
):
    """
    (Positive) Test deposit logic
    Given
        - Initialized Leveraged staking state account
        - Source wallet (Sol wallet)
        - Target wallet (txt_sol_spl_token_wallet)
        - main test account (Fee payer)
        - Initialized token pair
    Scenario steps:
        - Start lsbot
        - Make deposit 0.1 SOL
        - Check txtSOL price changing
        - Check SOL amount
        - Check txtSOL amount
        - Check LTV health
        - Check LTV increase
    """
    client = Client(cfg.validator)
    pyth = PythAccount(
        oracle_kp=cfg.spl_record,
        main_test_wallet=main_test_wallet,
        main_test_wallet_path=main_test_wallet_path,
    )

    sol_price = pyth.show_price(ref_keys.pyth_sol_price)
    ls_state = Account(init_ls_state_for_feature.public_key).get_info(LS_STATE_LAYOUT)
    deposit_fee = ls_state["deposit_fee"] / (10**18)
    ltv_high = ls_state["ltv_high"] / (10**18)
    ltv_low = ls_state["ltv_low"] / (10**18)

    prev_source_acc_balance = client.get_token_account_balance(sol_spl_token_wallet)[
        "result"
    ]["value"]["uiAmount"]
    prev_txt_sol_acc_balance = client.get_token_account_balance(
        txt_sol_spl_token_wallet
    )["result"]["value"]["uiAmount"]

    obligation = address.find_obligation(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )

    amount_deposit = int(amount * (10**9))
    call_deposit_instruction(
        ref_keys=ref_keys,
        amount=amount_deposit,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    count = 0
    count_for_exit = 0
    while count < 2:
        time.sleep(5)
        obligation_info = Account(obligation).get_info(OBLIGATION_LAYOUT)
        borrow = obligation_info["borrowed_value"] / (10**18)
        loan = obligation_info["deposited_value"] / (10**18)
        ltv = borrow / loan
        logger.info(f"{ltv_high} {ltv} {ltv_low}")
        if ltv_high > ltv > ltv_low:
            count += 1
        else:
            count = 0
        count_for_exit += 1
        if count_for_exit > 50:
            raise Exception("Too long waiting for correct ltv")

    ls_state = Account(init_ls_state_for_feature.public_key).get_info(LS_STATE_LAYOUT)
    exchange_rate = ls_state["exchange_rate"]
    txt_sol_price = exchange_rate["pool_value"] / exchange_rate["txt_sol_supply"]

    obligation_info = Account(obligation).get_info(OBLIGATION_LAYOUT)
    borrow = obligation_info["borrowed_value"] / (10**18)
    loan = obligation_info["deposited_value"] / (10**18)
    ltv = borrow / loan

    post_source_acc_balance = client.get_token_account_balance(sol_spl_token_wallet)[
        "result"
    ]["value"]["uiAmount"]
    post_txt_sol_acc_balance = client.get_token_account_balance(
        txt_sol_spl_token_wallet
    )["result"]["value"]["uiAmount"]

    logger.info(txt_sol_spl_token_wallet)

    logger.info("Check txtSOL price changing")
    assert txt_sol_price > 0, "txtSOL price unchanging"

    logger.info("Check SOL amount")
    assert (
        abs((prev_source_acc_balance - post_source_acc_balance) - amount) < 10**-9
    ), "Check SOL amount fail"

    logger.info("Check txtSOL amount")
    assert (
        abs(
            (post_txt_sol_acc_balance - prev_txt_sol_acc_balance)
            - amount * (1 - deposit_fee) / txt_sol_price
        )
        < 1
        and (post_txt_sol_acc_balance - prev_txt_sol_acc_balance) > 0
    ), "Check txtSOL amount fail"

    logger.info("Check LTV health")
    assert ltv_high > ltv > ltv_low, "Check LTV health fail"

    logger.info("Check LTV increase")
    assert (
        (amount * (1 - deposit_fee) * sol_price / (1 - ltv_high - 0.1))
        > loan
        > (amount * (1 - deposit_fee) * sol_price / (1 - ltv_low + 0.1))
    ), "Check LTV increase fail"
