import json
import logging
import os
import time
from io import StringIO
from typing import (
    Dict,
    Tuple,
)

import pytest
import toml
import yaml
from py.xml import html
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client

from config import (
    CREDS_DIR,
    cfg,
)
from src import entities
from src.dex_connector import address as dex_address
from src.dex_connector.executor import DexConnectorExecutor
from src.entities import (
    DexConfig,
    DexSettings,
)
from src.helpers import (
    Account,
    LSbot,
    Wallet,
)
from src.leverage_staking import (
    LeverageStakingExecutor,
    address as ls_address,
)
from src.leverage_staking.layout import LS_STATE_LAYOUT
from src.leverage_staking.utils import create_ls_state_account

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


@pytest.fixture(scope="session")
def main_test_wallet_path() -> str:
    return os.path.join(CREDS_DIR, "main_test_wallet.json")


@pytest.fixture(scope="session")
def main_test_wallet(main_test_wallet_path: str) -> Keypair:
    kp = Keypair.generate()

    Wallet(keypair=kp).air_drop_sol(1000)
    logger.info(f"main_test_wallet: {kp.public_key}")
    # save keypair to creds dir
    with open(main_test_wallet_path, "w+") as f:
        json.dump(kp.to_solders().to_bytes_array(), f)

    return kp


@pytest.fixture(scope="module")
def init_ls_state_for_feature(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    init_ls_bot,
) -> Keypair:
    logger.info("Create initialized leveraged staking state")

    ls_keypair = create_ls_state_account(main_test_wallet)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    LeverageStakingExecutor().init_invest(
        ls_state=ls_keypair.public_key,
        ref_keys=ref_keys,
        c_sol_mint=cfg.sol_collateral_mint,
        admin_authority=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    LeverageStakingExecutor().set_rewards_ts(
        ls_state=ls_keypair.public_key,
        admin_authority=main_test_wallet.public_key,
        timestamp=int(time.time()),
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    logger.info(f"Create ls state success: PublicKey: {ls_keypair.public_key}")

    if init_ls_bot.is_sleep:
        init_ls_bot.run(ls_keypair.public_key)
    else:
        init_ls_bot.restart(ls_keypair.public_key)

    return ls_keypair


@pytest.fixture()
def sol_spl_token_wallet(main_test_wallet: Keypair) -> PublicKey:
    new_keypair = Keypair()
    source_transfer_wallet = Keypair()
    Wallet(keypair=source_transfer_wallet).air_drop_sol(1000)
    Wallet(keypair=new_keypair).create_native_spl_token_account(
        main_test_wallet, source_transfer_wallet, (1000000000 * 10)
    )
    return new_keypair.public_key


@pytest.fixture()
def txt_sol_spl_token_wallet(
    init_ls_state_for_feature: Keypair, main_test_wallet: Keypair
) -> PublicKey:
    new_keypair = Keypair()
    mint = ls_address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )
    Wallet(keypair=new_keypair).create_spl_token_account(main_test_wallet, mint)
    return new_keypair.public_key


@pytest.fixture(scope="session")
def session_initialized_token_pair(
    main_test_wallet: Keypair, main_dex_config: DexConfig
):
    """
    Initialize main dex token pair
    As authority and funder used main_test_wallet
    """
    # TODO не проходит инициализация с другим authority
    DexConnectorExecutor().initialize_pair(
        main_test_wallet=main_test_wallet.public_key,
        config=main_dex_config,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    return dex_address.get_token_pair_state(
        program_id=DexConnectorExecutor.MAIN_PROGRAM_ID,
        market=main_test_wallet.public_key,
        mint_first=main_dex_config.primary_mint,
        mint_second=main_dex_config.secondary_mint,
    )


@pytest.fixture(scope="session")
def ref_keys(
    main_test_wallet: Keypair, main_test_wallet_path: str
) -> entities.ReferentialKeys:
    logger.info("Use initialized leveraged staking config")

    with open(cfg.ls_config) as f:
        data = toml.load(f)["ref_keys"]
        keys = entities.ReferentialKeys(**{k: PublicKey(v) for k, v in data.items()})

    logger.info(
        f"Referential Keys config:\n{json.dumps(keys.as_dict(), sort_keys=True, indent=4)}"
    )

    return keys


@pytest.fixture(scope="session")
def strategy_config() -> entities.LeverageStakingConfigExternal:
    with open(cfg.ls_config) as f:
        data = toml.load(f)["strategy_config"]
        return entities.LeverageStakingConfigExternal(
            ltv_low=data["ltv_low"],
            ltv_high=data["ltv_high"],
            ltv_max=data["ltv_max"],
            profit_percent=data["profit_percent"],
            deposit_fee=data["deposit_fee"],
            profit_calc_interval=data["profit_calc_interval"],
            swap_max_price_impact=data["swap_max_price_impact"],
            gas_refill_max_rate=data["gas_refill_max_rate"],
            max_pool_value=data["max_pool_value"],
            csol_safety_factor=data["csol_safety_factor"],
            max_withdraw=data["max_withdraw"],
            rewards_apr=data["rewards_apr"],
            manual_preferred_stsol_price=data["manual_preferred_stsol_price"],
        )


@pytest.fixture(scope="session")
def dex_configs() -> Dict[Tuple[PublicKey, PublicKey], DexConfig]:
    with open(cfg.dex_configs, "r") as f:
        # fix incorrect yml key format
        raw_data = f.read().strip().replace("[", "").replace("]", "")

        conf_data = yaml.safe_load(StringIO(raw_data))

    dex_configs = {}

    for token_pair, dex_conf_by_id in conf_data.items():
        primary_mint, secondary_mint = token_pair.split(",")

        primary_mint = PublicKey(primary_mint.strip())
        secondary_mint = PublicKey(secondary_mint.strip())

        dex_configs[(primary_mint, secondary_mint)] = DexConfig(
            primary_mint=primary_mint,
            secondary_mint=secondary_mint,
            primary_pyth_feed=cfg.dex_primary_pyth_feed,
            secondary_pyth_feed=cfg.dex_secondary_pyth_feed,
            dex_settings=[
                DexSettings(
                    dex_id=dex_id,
                    single_swap_vol=dex_config["single_swap_vol"],
                    slots_to_relax=dex_config["slots_to_relax"],
                )
                for dex_id, dex_config in dex_conf_by_id.items()
            ],
            mint_owner=cfg.host_identity,
        )

    return dex_configs


@pytest.fixture(scope="session")
def main_dex_config(
    dex_configs: Dict[Tuple[PublicKey, PublicKey], DexConfig]
) -> DexConfig:
    return dex_configs[next(iter(dex_configs))]


@pytest.fixture(scope="module")
def dex_authority() -> Keypair:
    return Keypair.generate()


@pytest.fixture(scope="module")
def initialized_token_pair(
    main_test_wallet: Keypair, main_dex_config: DexConfig, dex_authority: Keypair
) -> PublicKey:
    """
    Initialize main dex token pair
    As authority and funder used main_test_wallet
    :return PairState pda address
    """
    DexConnectorExecutor().initialize_pair(
        main_test_wallet=main_test_wallet.public_key,
        config=main_dex_config,
        authority=dex_authority.public_key,
        market=dex_authority.public_key,
    ).execute(
        fee_payer=main_test_wallet.public_key, signers=[main_test_wallet, dex_authority]
    )

    return dex_address.get_token_pair_state(
        program_id=DexConnectorExecutor.MAIN_PROGRAM_ID,
        market=dex_authority.public_key,
        mint_first=main_dex_config.primary_mint,
        mint_second=main_dex_config.secondary_mint,
    )


@pytest.fixture(scope="session")
def init_ls_bot(main_test_wallet_path: str) -> LSbot:
    ls_bot = LSbot(
        ls_bot_mock_path=cfg.ls_bot_mock_path,
        ls_program_id=cfg.ls_program,
        gas_wallet_path=cfg.gas_wallet_path,
        whirpool_id=cfg.dex_whirlpool_program,
        whirpool_pool=cfg.dex_whirlpool_account,
        main_test_wallet_path=main_test_wallet_path,
    )
    yield ls_bot
    if not ls_bot.is_sleep:
        ls_bot.kill()


# @pytest.fixture(scope="session", autouse=True)
# def check_ls_state_version(
#     ref_keys: entities.ReferentialKeys,
#     strategy_config: entities.LeverageStakingConfigExternal,
#     main_test_wallet: Keypair,
# ):
#     """
#     Check Leveraged Staking program version
#     """
#     logger.info(f"Check Leveraged Staking program version is {cfg.ls_program_version}")
#
#     ls_keypair = create_ls_state_account(main_test_wallet)
#
#     LeverageStakingExecutor().init(
#         ref_keys=ref_keys,
#         strategy_config=strategy_config,
#         ls_state=ls_keypair.public_key,
#         funder_account=main_test_wallet.public_key,
#     ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])
#
#     account_info = Account(ls_keypair.public_key).get_info(LS_STATE_LAYOUT)
#     program_version = bytearray(account_info["program_version"][:-3]).decode()
#     if cfg.ls_program_version != program_version:
#         raise Exception("Incorrect Leveraged Staking program version")
