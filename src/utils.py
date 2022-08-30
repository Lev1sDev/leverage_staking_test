import functools
import json
import logging
import time

from solana.rpc.api import Client
from solana.rpc.core import RPCException

from config import cfg

logger = logging.getLogger(__name__)


def prepare_rpc_exception(exc: RPCException) -> str:
    return json.dumps(exc.args[0], sort_keys=True, indent=4)


def wait_transaction_finalized(fn):
    @functools.wraps(fn)
    def wrap(self, *args, **kwargs):
        resp = fn(self, *args, **kwargs)
        signature = resp["result"]

        client = Client(cfg.validator)

        while True:
            status_data = client.get_signature_statuses([signature])["result"]["value"][
                0
            ]

            if status_data and status_data["confirmationStatus"] == "finalized":
                break

            time.sleep(1)

        return resp

    return wrap


def retry_fn(max_retries: int):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            count = 0
            while count < max_retries:
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    logger.exception(e)
                    logger.info(f"Wait 1 seconds and Retry...")
                    count += 1
                    time.sleep(1)
                    logger.info(f"Attempt {count}")

        return wrapper

    return decorator
