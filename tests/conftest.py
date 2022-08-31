import json
import logging
import os

import pytest
import toml
from py.xml import html
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import (
    CREDS_DIR,
    cfg,
)
from src import (
    address,
    entities,
)
from spl.token import constants as spl_constants
from src.helpers import (
    PythAccount,
    Solend,
    SplMint,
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


def initialize_mint_and_wallet(main_test_wallet: Keypair, spl_wallet: Keypair = None):
    mint = Keypair.generate()

    mint_helper = SplMint(mint)

    mint_helper.create(
        payer=main_test_wallet, mint_authority=main_test_wallet.public_key
    )

    spl_wallet = spl_wallet or Keypair.generate()

    Wallet(keypair=spl_wallet).spl_create(payer=main_test_wallet, mint=mint.public_key)

    mint_helper.mint_tokens(
        payer=main_test_wallet,
        dest=spl_wallet.public_key,
        mint_authority=main_test_wallet.public_key,
        amount=100000000,
    )

    return mint


@pytest.fixture(autouse=True, scope="session")
def main_test_wallet_path() -> str:
    return os.path.join(CREDS_DIR, "main_test_wallet.json")


@pytest.fixture(autouse=True, scope="session")
def main_test_wallet(main_test_wallet_path: str) -> Keypair:
    kp = Keypair.generate()

    Wallet(keypair=kp).air_drop_sol(20)

    # save keypair to creds dir
    with open(main_test_wallet_path, "w+") as f:
        json.dump(kp.to_solders().to_bytes_array(), f)

    return kp


@pytest.fixture(autouse=True, scope="session")
def ref_keys(
    main_test_wallet: Keypair, main_test_wallet_path: str
) -> entities.ReferentialKeys:
    if cfg.use_pre_init_config:
        logger.info("Use initialized leveraged staking config")

        with open(cfg.ls_config) as f:
            data = toml.load(f)["ref_keys"]
            keys = entities.ReferentialKeys(
                **{k: PublicKey(v) for k, v in data.items()}
            )
    else:
        logger.info("Setup leveraged staking config")

        spl_sol_wallet = Keypair.generate()
        spl_st_sol_wallet = Keypair.generate()
        oracle_addr = cfg.spl_record
        solend_program = cfg.solend_program

        pyth_sol_data = PythAccount(
            price_seed="SOL_PRICE",
            product_seed="SOL_PRODUCT",
            ref_price=cfg.sol_ref_addr,
            ref_product=cfg.sol_ref_product,
            oracle_kp=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        ).config()

        pyth_st_sol_data = PythAccount(
            price_seed="STSOL_PRICE",
            product_seed="STSOL_PRODUCT",
            ref_price=cfg.sol_ref_addr,
            ref_product=cfg.sol_ref_product,
            oracle_kp=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        ).config()

        logger.info("Creating sol mint")
        initialize_mint_and_wallet(main_test_wallet, spl_wallet=spl_sol_wallet)

        logger.info("Creating st sol mint")
        st_sol_mint = initialize_mint_and_wallet(
            main_test_wallet, spl_wallet=spl_st_sol_wallet
        )

        solend_lending_market = Solend(solend_program.public_key).setup_lending_market(
            oracle_addr=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        )

        logger.info("Creating sol reserve")
        solend_sol_reserve = Solend(solend_program.public_key).setup_reserve(
            lending_market=solend_lending_market,
            source=spl_sol_wallet,
            pyth_price=pyth_sol_data["price_addr"],
            pyth_product=pyth_sol_data["product_addr"],
            main_test_wallet_path=main_test_wallet_path,
        )

        logger.info("Creating st sol reserve")
        solend_st_sol_reserve = Solend(cfg.solend_program.public_key).setup_reserve(
            lending_market=solend_lending_market,
            source=spl_st_sol_wallet,
            pyth_price=pyth_sol_data["price_addr"],
            pyth_product=pyth_sol_data["product_addr"],
            main_test_wallet_path=main_test_wallet_path,
        )

        # keys = entities.ReferentialKeys(
        #     solend_id=solend_program.public_key,
        #     solend_lending_market=solend_lending_market,
        #     solend_sol_reserve=solend_sol_reserve,
        #     solend_st_sol_reserve=solend_st_sol_reserve,
        #     pyth_st_sol_price=pyth_sol_data["price_addr"],
        #     pyth_sol_price=pyth_st_sol_data["price_addr"],
        #     dex_connector_id=cfg.dex_connector_id,
        #     lido_id=cfg.lido_id,
        #     lido_state=cfg.lido_state,
        #     st_sol_mint=st_sol_mint.public_key,
        #     admin_authority=PublicKey(1),
        # )

    logger.info(
        f"Referential Keys config:\n{json.dumps(keys.as_dict(), sort_keys=True, indent=4)}"
    )

    return keys


@pytest.fixture()
def simple_wallet(main_test_wallet: Keypair) -> Keypair:
    kp = Keypair.generate()
    mint = spl_constants.WRAPPED_SOL_MINT
    Wallet(keypair=kp).spl_create(payer=main_test_wallet, mint=mint)
    return kp


# @pytest.fixture(autouse=True, scope="session")
# def strategy_config() -> entities.LeverageStakingConfigExternal:
#     return entities.LeverageStakingConfigExternal(
#         min_ltv=10000000000,  # 1
#         max_ltv=100000000000,  # 10
#         profit_percent=2000000000,  # 2%
#         profit_calc_interval=1000,  # Once per 1000 slots i.e. per 400 sec
#         max_pool_value=100000000000000,  # 100000 - SOL
#         profit_wallet=PublicKey("PRFQ1B51pEcdiRuBmY2ej3ustmsUbznh8qiFfRUdKp6"),
#     )
