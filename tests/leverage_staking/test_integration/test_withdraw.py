import logging

from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException
from solana.utils.helpers import decode_byte_string

from config import cfg
from src import entities
from src.leverage_staking.layout import SPL_TOKEN_ACCOUNT_LAYOUT
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit,
)
from tests.leverage_staking.test_integration.conftest import call_withdraw

logger = logging.getLogger(__name__)


def test_success_withdraw_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success SetupWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL) and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Transaction success return correct signature
    """
    amount = 1

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=simple_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    try:
        logger.info(f"Setup withdraw {amount} txt SOL and claim withdraw")
        call_withdraw(
            ref_keys=ref_keys,
            amount=amount,
            source_wallet=txt_sol_spl_token_wallet,
            target_wallet=simple_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_withdraw_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet balance after SetupWithdraw and ClaimWithdraw instructions
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL wallet
        - main test account
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL) and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Source wallet has correct balance
    """
    amount = 1

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=simple_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    client = Client(cfg.validator)

    resp = client.get_account_info(txt_sol_spl_token_wallet.public_key)
    pre_source_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    logger.info(f"Setup withdraw {amount} txt SOL and claim withdraw")
    call_withdraw(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=simple_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    resp = client.get_account_info(txt_sol_spl_token_wallet.public_key)
    post_source_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    assert float(pre_source_balance) > float(post_source_balance)


def test_success_withdraw_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet balance after SetupWithdraw and ClaimWithdraw instructions
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL) and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Target wallet has correct balance
    """
    amount = 1

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=simple_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    client = Client(cfg.validator)

    pre_target_balance = client.get_balance(simple_wallet.public_key)["result"]["value"]

    logger.info(f"Setup withdraw {amount} txt SOL and claim withdraw")
    call_withdraw(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=simple_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_target_balance = client.get_balance(simple_wallet.public_key)["result"][
        "value"
    ]
    assert float(post_target_balance) > float(pre_target_balance)
