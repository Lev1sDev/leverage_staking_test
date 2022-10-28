import json
import logging

from _pytest._code import ExceptionInfo
from solana.publickey import PublicKey

from src.helpers import Account
from src.leverage_staking.layout import (
    LS_STATE_LAYOUT,
    REBALANCE_STATE_LAYOUT,
)

logger = logging.getLogger(__name__)


def is_rpc_error_found(exc: ExceptionInfo, error_pattern: str) -> bool:
    logs = exc.value.args[0]["data"]["logs"]
    logger.info("Exception log data \n" f"{json.dumps(logs, sort_keys=True, indent=4)}")
    return any([error_pattern in log for log in logs])


def check_rebalance_state_status(ls_state: PublicKey, status: str):
    ls_state = Account(ls_state).get_info(LS_STATE_LAYOUT)
    return (
        getattr(REBALANCE_STATE_LAYOUT.enum, status).index
        == ls_state["rebalance_state"]
    )
