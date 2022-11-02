import logging

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.core import RPCException

from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)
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

    with pytest.raises(RPCException) as exc:
        (
            LeverageStakingExecutor()
            .update_exchange_rate(
                init_ls_state_for_feature.public_key,
                ref_keys,
                main_test_wallet.public_key,
            )
            .claim_withdraw(
                ls_state=init_ls_state_for_feature.public_key,
                source_wallet=txt_sol_spl_token_wallet,
                target_wallet=sol_spl_token_wallet,
            )
            .execute(
                fee_payer=main_test_wallet.public_key,
                signers=[main_test_wallet],
            )
        )
    assert is_rpc_error_found(exc, "withdraw request with target wallet")
