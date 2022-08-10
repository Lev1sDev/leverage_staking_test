import os

import pytest
import toml
from py.xml import html
from solana.publickey import PublicKey

from config import (
    CREDS_DIR,
    cfg,
)
from src import entities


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


@pytest.fixture(autouse=True, scope="session")
def ref_keys() -> entities.ReferentialKeys:
    with open(os.path.join(CREDS_DIR, cfg.ls_config_path)) as f:
        data = toml.load(f)["ref_keys"]
        return entities.ReferentialKeys(**{k: PublicKey(v) for k, v in data.items()})


@pytest.fixture(autouse=True, scope="session")
def strategy_config() -> entities.LeverageStakingConfigExternal:
    with open(os.path.join(CREDS_DIR, cfg.ls_config_path)) as f:
        data = toml.load(f)["strategy_config"]
        return entities.LeverageStakingConfigExternal(
            min_ltv=data["min_ltv"],
            max_ltv=data["max_ltv"],
            profit_percent=data["profit_percent"],
            profit_calc_interval=data["profit_calc_interval"],
            max_pool_value=data["max_pool_value"],
            profit_wallet=PublicKey(data["profit_wallet"]),
        )
