from typing import (
    Dict,
    Union,
)

from solana.keypair import Keypair

from src.entities import (
    LeverageStakingConfigExternal,
    ReferentialKeys,
)
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.utils import create_ls_state_account


def call_instruction(
    ref_keys: ReferentialKeys,
    strategy_config: LeverageStakingConfigExternal,
    main_test_account: Keypair,
    admin_authority: Keypair = None,
    ls_state: Keypair = None,
) -> Dict[str, Union[Keypair, str]]:
    ls_executor = LeverageStakingExecutor()

    if not ls_state:
        ls_state = create_ls_state_account(main_test_account)
        admin_authority = main_test_account
        (
            ls_executor.init(
                ls_state=ls_state.public_key,
                ref_keys=ref_keys,
                strategy_config=strategy_config,
                funder_account=main_test_account.public_key,
            ).execute(
                fee_payer=main_test_account.public_key, signers=[main_test_account]
            )
        )

    resp = ls_executor.set_config(
        strategy_config=strategy_config,
        admin_authority=admin_authority.public_key,
        ls_state=ls_state.public_key,
    ).execute(
        fee_payer=main_test_account.public_key,
        signers=[main_test_account, admin_authority],
    )

    return {"ls_state": ls_state, "signature": resp["result"]}
