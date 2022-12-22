import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from config import cfg
from src.helpers import Account
from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)
from src.leverage_staking.layout import RESERVE_LAYOUT
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)


def test_withdraw_request_not_found(
    ref_keys: entities.ReferentialKeys,
    txt_sol_spl_token_wallet: PublicKey,
    sol_spl_token_wallet: PublicKey,
    main_test_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
    session_initialized_token_pair: PublicKey,
):
    """
    Check failed ClaimWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - Source wallet (txt_sol_spl_token_wallet)
        - Target wallet (Sol wallet)
        - main test wallet (Fee payer)
    When
        - Send instruction ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target wallet (SOL wallet)
    Then
        - Transaction failed: withdraw request with target wallet not found
    """

    sol_reserve = Account(public_key=ref_keys.solend_sol_reserve).get_info(
        RESERVE_LAYOUT
    )
    sol_reserve_liquidity_supply = PublicKey(sol_reserve["liquidity"]["supply_pubkey"])
    switchboard_sol_price = PublicKey(
        sol_reserve["liquidity"]["switchboard_oracle_pubkey"]
    )

    with pytest.raises(RPCException) as exc:
        (
            LeverageStakingExecutor()
            .update_exchange_rate(
                init_ls_state_for_feature.public_key,
                ref_keys,
                main_test_wallet.public_key,
            )
            .claim_withdraw(
                ref_keys=ref_keys,
                ls_state=init_ls_state_for_feature.public_key,
                source_wallet=txt_sol_spl_token_wallet,
                target_wallet=sol_spl_token_wallet,
                c_sol_mint=cfg.sol_collateral_mint,
                solend_sol_supply=sol_reserve_liquidity_supply,
                switchboard_sol_price=switchboard_sol_price,
            )
            .execute(
                fee_payer=main_test_wallet.public_key,
                signers=[main_test_wallet],
            )
        )
    assert is_rpc_error_found(exc, "withdraw request with target wallet")
