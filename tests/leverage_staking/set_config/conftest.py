from solana.keypair import Keypair
from solana.publickey import PublicKey

from src.entities import LeverageStakingConfigExternal
from src.leverage_staking import LeverageStakingExecutor


def call_instruction(
    ls_state: PublicKey,
    admin_authority: Keypair,
    fee_payer: Keypair,
    strategy_config: LeverageStakingConfigExternal,
):
    result = (
        LeverageStakingExecutor()
        .set_config(
            strategy_config=strategy_config,
            admin_authority=admin_authority.public_key,
            ls_state=ls_state,
        )
        .execute(fee_payer=fee_payer.public_key, signers=[admin_authority, fee_payer])
    )

    return result
