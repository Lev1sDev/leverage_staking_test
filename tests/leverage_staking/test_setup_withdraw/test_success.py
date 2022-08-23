import logging

from solana.keypair import Keypair
from solana.rpc.api import Client
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit
)
from tests.leverage_staking.test_setup_withdraw.conftest import (
    call_instruction as call_setup_withdraw
)

logger = logging.getLogger(__name__)


def test_success_setup_withdraw_transaction(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    sol_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check success SetupWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Transaction success return correct signature
    """
    amount = 1

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_account=sol_wallet,
        target_account=txt_sol_spl_token_wallet,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    try:
        call_setup_withdraw(
            ref_keys=ref_keys,
            amount=amount,
            source_account=txt_sol_spl_token_wallet,
            target_account=sol_wallet,
            main_test_account=main_test_account,
            ls_state=init_ls_state_for_feature,
        )
    except RPCException as exc:
        assert False, exc


def test_success_setup_withdraw_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    sol_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check source wallet balance after SetupWithdraw instruction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL wallet
        - main test account
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Source wallet has correct balance
    """

    logger.info(f"Create deposit 1 SOL")

    amount = 1
    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_account=sol_wallet,
        target_account=txt_sol_spl_token_wallet,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    client = Client(cfg.validator)
    pre_source_balance = client.get_balance(
        txt_sol_spl_token_wallet.public_key
    )["result"]["value"]

    logger.info(f"Setup withdraw 1 txt SOL")
    call_setup_withdraw(
        ref_keys=ref_keys,
        amount=amount,
        source_account=txt_sol_spl_token_wallet,
        target_account=sol_wallet,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    post_source_balance = client.get_balance(
        txt_sol_spl_token_wallet.public_key
    )["result"]["value"]
    assert float(pre_source_balance) == float(post_source_balance)


def test_success_setup_withdraw_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    sol_wallet: Keypair,
    txt_sol_spl_token_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check target wallet balance after SetupWithdraw instruction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account
    When
        - Send instruction deposit (1 SOL)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw (1 SOL)
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Target wallet has correct balance
    """
    amount = 1

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_account=sol_wallet,
        target_account=txt_sol_spl_token_wallet,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    client = Client(cfg.validator)

    pre_target_balance = client.get_balance(sol_wallet.public_key)["result"][
        "value"
    ]

    call_setup_withdraw(
        ref_keys=ref_keys,
        amount=amount,
        source_account=txt_sol_spl_token_wallet,
        target_account=sol_wallet,
        main_test_account=main_test_account,
        ls_state=init_ls_state_for_feature,
    )

    post_target_balance = client.get_balance(sol_wallet.public_key)["result"][
        "value"
    ]
    assert float(pre_target_balance) == float(post_target_balance)
