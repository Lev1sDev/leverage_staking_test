import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities
from tests.utils import is_rpc_error_found

from .conftest import call_instruction


def test_assert_exception_after_re_init_contract(
    ref_keys: entities.ReferentialKeys,
    new_ls_state_account: Keypair,
    main_test_account: Keypair,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    """
    Re init leveraged staking state account
    Given
        - referential keys
        - Default main test account(fee payer)
    When
        - Init contract twice in difference transactions
    Then
        - Transaction must be return RpcException
    """
    call_instruction(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=new_ls_state_account.public_key,
        funder=main_test_account,
        fee_payer=main_test_account,
    )

    with pytest.raises(RPCException) as exc:
        call_instruction(
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            ls_state=new_ls_state_account.public_key,
            funder=main_test_account,
            fee_payer=main_test_account,
        )

    assert is_rpc_error_found(exc, "reinitialization attempt")
