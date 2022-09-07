from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.rpc.core import RPCException
from solana.utils.helpers import decode_byte_string

from config import cfg
from src import entities
from src.leverage_staking.layout import SPL_TOKEN_ACCOUNT_LAYOUT
from tests.leverage_staking.test_deposit.conftest import call_instruction


def test_success_deposit_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success deposit transaction
    Given
        - Initialized Leveraged staking state account
        - Source wallet (Sol wallet)
        - Target wallet (txt_sol_spl_token_wallet)
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Transaction success return correct signature
    """
    try:
        call_instruction(
            ref_keys=ref_keys,
            amount=1,
            source_wallet=simple_wallet,
            target_wallet=txt_sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_deposit_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source wallet
        - Target wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Source wallet has correct balance
    """
    client = Client(cfg.validator)

    pre_source_acc_balance = client.get_balance(simple_wallet.public_key)["result"][
        "value"
    ]

    call_instruction(
        ref_keys=ref_keys,
        amount=1,
        source_wallet=simple_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    post_source_acc_balance = client.get_balance(simple_wallet.public_key)["result"][
        "value"
    ]

    assert float(pre_source_acc_balance) > float(post_source_acc_balance)


def test_success_deposit_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_wallet: Keypair,
    simple_wallet: Keypair,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet balance after deposit
    Given
        - Initialized Leveraged staking state account
        - Source wallet
        - Target wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit(1 SOL) from Source wallet to Target wallet
    Then
        - Target wallet has correct balance
    """
    client = Client(cfg.validator)

    resp = client.get_account_info(txt_sol_spl_token_wallet)
    pre_txt_sol_acc_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    call_instruction(
        ref_keys=ref_keys,
        amount=1,
        source_wallet=simple_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    resp = client.get_account_info(txt_sol_spl_token_wallet)
    post_txt_sol_acc_balance = SPL_TOKEN_ACCOUNT_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )["amount"]

    assert float(post_txt_sol_acc_balance) > float(pre_txt_sol_acc_balance)
