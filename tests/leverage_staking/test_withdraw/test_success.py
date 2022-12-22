import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src import entities
from src.helpers import Account
from src.leverage_staking.layout import (
    RESERVE_LAYOUT,
    SPL_TOKEN_ACCOUNT_LAYOUT,
)
from tests.leverage_staking.test_deposit.conftest import (
    call_instruction as call_deposit,
)
from tests.leverage_staking.test_withdraw.conftest import call_withdraw

logger = logging.getLogger(__name__)


def test_success_withdraw_transaction(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check success SetupWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account (Fee payer)
    When
        - Send instruction deposit 102 SOL
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 100 SOL and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Transaction success return correct signature
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    sol_reserve = Account(public_key=ref_keys.solend_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    sol_reserve_liquidity_supply = PublicKey(sol_reserve["liquidity"]["supply_pubkey"])
    switchboard_sol_price = PublicKey(
        sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    try:
        logger.info(f"Setup withdraw {source_balance} txt SOL and claim withdraw")
        call_withdraw(
            ref_keys=ref_keys,
            amount=source_balance,
            source_wallet=txt_sol_spl_token_wallet,
            target_wallet=sol_spl_token_wallet,
            main_test_wallet=main_test_wallet,
            ls_state=init_ls_state_for_feature,
            c_sol_mint=cfg.sol_collateral_mint,
            solend_sol_supply=sol_reserve_liquidity_supply,
            switchboard_sol_price=switchboard_sol_price,
        )
    except RPCException as exc:
        assert False, exc


def test_success_withdraw_balance_source_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check source wallet balance after SetupWithdraw and ClaimWithdraw instructions
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL wallet
        - main test account
    When
        - Send instruction deposit 102 SOL (Amount + Fee)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 100 SOL and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Source wallet has correct balance
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    pre_source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    sol_reserve = Account(public_key=ref_keys.solend_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    sol_reserve_liquidity_supply = PublicKey(sol_reserve["liquidity"]["supply_pubkey"])
    switchboard_sol_price = PublicKey(
        sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    logger.info(f"Setup withdraw {pre_source_balance} txt SOL and claim withdraw")
    call_withdraw(
        ref_keys=ref_keys,
        amount=pre_source_balance,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
        c_sol_mint=cfg.sol_collateral_mint,
        solend_sol_supply=sol_reserve_liquidity_supply,
        switchboard_sol_price=switchboard_sol_price,
    )

    post_source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]

    assert float(pre_source_balance) > float(post_source_balance)


def test_success_withdraw_balance_target_wallet(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    sol_spl_token_wallet: PublicKey,
    txt_sol_spl_token_wallet: PublicKey,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check target wallet balance after SetupWithdraw and ClaimWithdraw instructions
    Given
        - Initialized Leveraged staking state account
        - SOL wallet
        - Txt SOL spl token wallet
        - main test account
    When
        - Send instruction deposit 102 SOL (Amount + Fee)
        from Source wallet (SOL wallet) to Target account (Txt SOL spl token wallet)
        - Send instruction SetupWithdraw 100 SOL and ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Target wallet has correct balance
    """
    amount = 100

    logger.info(f"Create deposit {amount} SOL")

    call_deposit(
        ref_keys=ref_keys,
        amount=amount,
        source_wallet=sol_spl_token_wallet,
        target_wallet=txt_sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
    )

    pre_target_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    source_balance = Account(txt_sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    sol_reserve = Account(public_key=ref_keys.solend_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    sol_reserve_liquidity_supply = PublicKey(sol_reserve["liquidity"]["supply_pubkey"])
    switchboard_sol_price = PublicKey(
        sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    logger.info(f"Setup withdraw {source_balance} txt SOL and claim withdraw")
    call_withdraw(
        ref_keys=ref_keys,
        amount=source_balance,
        source_wallet=txt_sol_spl_token_wallet,
        target_wallet=sol_spl_token_wallet,
        main_test_wallet=main_test_wallet,
        ls_state=init_ls_state_for_feature,
        c_sol_mint=cfg.sol_collateral_mint,
        solend_sol_supply=sol_reserve_liquidity_supply,
        switchboard_sol_price=switchboard_sol_price,
    )

    post_target_balance = Account(sol_spl_token_wallet).get_info(
        SPL_TOKEN_ACCOUNT_LAYOUT
    )["amount"]
    assert float(post_target_balance) > float(pre_target_balance)
