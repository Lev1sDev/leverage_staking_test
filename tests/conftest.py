import json
import logging
import os
from typing import Tuple

import pytest
from py.xml import html
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants as spl_constants
from spl.token.client import Token

from config import (
    CREDS_DIR,
    cfg,
)
from src.helpers import (
    Wallet,
)

logger = logging.getLogger(__name__)


# ------------------ BEGIN PYTEST REPORT SETTINGS ------------------


def pytest_html_results_table_header(cells):
    cells.insert(2, html.th("Description"))
    # remove link col
    del cells[-1]


def pytest_html_results_table_row(report, cells):
    title = report.doc_string.split("Given")[0].strip()
    cells.insert(2, html.td(title))
    # remove link col
    del cells[-1]


def pytest_html_results_table_html(report, data):
    scenario = html.div(
        html.div(
            html.h3("Scenario", class_="scenario__title"),
            html.p(report.doc_string, class_="scenario__content"),
            class_="scenario",
        ),
        html.div(
            html.h3("Log result", class_="log_result__title"),
            html.p(report.log_result, class_="log_result__content"),
            class_="log_result",
        ),
        class_="test_info",
    )
    data.insert(0, scenario)
    data.insert(1, html.div(html.h3("Error trace")))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    report.doc_string = item.function.__doc__

    if report.when == "teardown":
        log_result = "\n".join([i[1] for i in report.sections])
        report.sections = []
        report.log_result = log_result


# ------------------ END PYTEST REPORT SETTINGS ------------------


def initialize_spl_token(main_test_wallet: Keypair) -> Tuple[Token, PublicKey]:
    client = Client(cfg.validator)

    spl_token = Token.create_mint(
        conn=client,
        payer=main_test_wallet,
        mint_authority=main_test_wallet.public_key,
        decimals=9,
        program_id=spl_constants.TOKEN_PROGRAM_ID,
    )

    spl_wallet = spl_token.create_account(owner=main_test_wallet.public_key)

    spl_token.mint_to(
        dest=spl_wallet, mint_authority=main_test_wallet, amount=100000000
    )

    return spl_token, spl_wallet


@pytest.fixture(autouse=True, scope="session")
def main_test_wallet_path() -> str:
    return os.path.join(CREDS_DIR, "main_test_wallet.json")


@pytest.fixture(autouse=True, scope="session")
def main_test_wallet(main_test_wallet_path: str) -> Keypair:
    kp = Keypair.generate()

    Wallet(keypair=kp).air_drop_sol(10)

    # save keypair to creds dir
    with open(main_test_wallet_path, "w+") as f:
        json.dump(kp.to_solders().to_bytes_array(), f)

    return kp


@pytest.fixture()
def simple_wallet(main_test_wallet: Keypair) -> Keypair:
    kp = Keypair.generate()
    mint = spl_constants.WRAPPED_SOL_MINT
    Wallet(keypair=kp).spl_create(payer=main_test_wallet, mint=mint)
    return kp
