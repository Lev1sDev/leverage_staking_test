from typing import (
    Dict,
    Union,
)

from solana.keypair import Keypair

from src.entities import LeverageStakingConfigExternal
from src.leverage_staking import LeverageStakingExecutor


def call_instruction(
    strategy_config: LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    ls_state: Keypair,
    admin_authority: Keypair,
) -> Dict[str, Union[Keypair, str]]:
    ls_executor = LeverageStakingExecutor()

    resp = ls_executor.set_config(
        strategy_config=strategy_config,
        admin_authority=admin_authority.public_key,
        ls_state=ls_state.public_key,
    ).execute(
        fee_payer=main_test_wallet.public_key,
        signers=[main_test_wallet, admin_authority],
    )

    return {"ls_state": ls_state, "signature": resp["result"]}
