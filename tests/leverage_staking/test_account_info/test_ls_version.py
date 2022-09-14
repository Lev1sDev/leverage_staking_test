from solana.keypair import Keypair

from config import cfg
from src.helpers import Account
from src.leverage_staking.layout import LS_STATE_LAYOUT


def test_success_transaction(
    init_ls_state_for_feature: Keypair,
):
    """
    Check Leveraged Staking program version
    """
    account_info = Account(init_ls_state_for_feature.public_key).get_info(
        LS_STATE_LAYOUT
    )
    program_version = bytearray(account_info["program_version"]).decode()
    assert cfg.program_version == program_version
