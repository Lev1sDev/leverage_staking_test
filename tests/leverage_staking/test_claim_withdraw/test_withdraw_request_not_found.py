import logging

import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src.leverage_staking import (
    LeverageStakingExecutor,
    entities,
)
from tests.utils import is_rpc_error_found

logger = logging.getLogger(__name__)


def test_withdraw_request_not_found(
    ref_keys: entities.ReferentialKeys,
    main_test_account: Keypair,
    source_wallet: Keypair,
    target_wallet: Keypair,
    init_ls_state_for_feature: Keypair,
):
    """
    Check failed ClaimWithdraw transaction
    Given
        - Initialized Leveraged staking state account
        - Source wallet
        - Target wallet
        - main test account
    When
        - Send instruction ClaimWithdraw
        from Source wallet (Txt SOL spl token wallet) to Target account (SOL wallet)
    Then
        - Transaction failed: withdraw request with target wallet not found
    """

    with pytest.raises(RPCException) as exc:
        (
            LeverageStakingExecutor()
            .update_exchange_rate(init_ls_state_for_feature.public_key, ref_keys)
            .claim_withdraw(
                ls_state=init_ls_state_for_feature.public_key,
                source_wallet=source_wallet.public_key,
                target_wallet=target_wallet.public_key,
            )
            .execute(
                fee_payer=main_test_account.public_key,
                signers=[main_test_account],
            )
        )
    assert is_rpc_error_found(exc, "withdraw request with target wallet")
