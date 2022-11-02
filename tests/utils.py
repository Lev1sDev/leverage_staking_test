import json
import logging

from _pytest._code import ExceptionInfo

logger = logging.getLogger(__name__)


def is_rpc_error_found(exc: ExceptionInfo, error_pattern: str) -> bool:
    logs = exc.value.args[0]["data"]["logs"]
    logger.info("Exception log data \n" f"{json.dumps(logs, sort_keys=True, indent=4)}")
    return any([error_pattern in log for log in logs])
