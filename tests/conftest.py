import json
import logging
import os

import pytest
from py.xml import html
from solana.keypair import Keypair

from config import (
    CREDS_DIR,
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
def simple_wallet() -> Keypair:
    kp = Keypair.generate()
    Wallet(keypair=kp).air_drop_sol(20)
    return kp
