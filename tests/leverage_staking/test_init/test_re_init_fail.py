import pytest
from solana.keypair import Keypair
from solana.rpc.core import RPCException

from src import entities

from .conftest import call_instruction


def test_assert_exception_after_re_init_contract(
    ref_keys: entities.ReferentialKeys,
    new_ls_state: Keypair,
    main_test_account: Keypair,
    strategy_config: entities.LeverageStakingConfigExternal,
):
    """
    Test re init contract
    """
    call_instruction(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=new_ls_state.public_key,
        funder=main_test_account,
        fee_payer=main_test_account,
    )

    with pytest.raises(RPCException):
        call_instruction(
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            ls_state=new_ls_state.public_key,
            funder=main_test_account,
            fee_payer=main_test_account,
        )
