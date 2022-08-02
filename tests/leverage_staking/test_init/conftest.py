import logging
import time

import pytest
from solana.keypair import Keypair
from solana.publickey import PublicKey

from src import entities
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture()
def new_ls_state(main_test_account: Keypair) -> Keypair:
    return create_ls_state_account(main_test_account)


def call_instruction(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    ls_state: PublicKey,
    fee_payer: Keypair,
    funder: Keypair,
):
    result = (
        LeverageStakingExecutor()
        .init(
            ref_keys=ref_keys,
            strategy_config=strategy_config,
            ls_state=ls_state,
            funder_account=funder.public_key,
        )
        .execute(fee_payer=fee_payer.public_key, signers=[fee_payer])
    )

    # wait after all wallets has been initialized
    time.sleep(15)

    return result
