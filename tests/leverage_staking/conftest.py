import json
import logging

import pytest
import toml
from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src import entities
from src.dex_connector import address as dex_address
from src.dex_connector.executor import DexConnectorExecutor
from src.entities import DexConfig
from src.helpers import (
    Account,
    LSbot,
    Wallet,
)
from src.leverage_staking import (
    LeverageStakingExecutor,
    address,
)
from src.leverage_staking.layout import LS_STATE_LAYOUT
from src.leverage_staking.utils import create_ls_state_account

logger = logging.getLogger(__name__)


@pytest.fixture(scope="module")
def init_ls_state_for_feature(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
    init_lsbot: LSbot,
) -> Keypair:
    logger.info("Create initialized leveraged staking state")

    ls_keypair = create_ls_state_account(main_test_wallet)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    logger.info(f"Create ls state success: PublicKey: {ls_keypair.public_key}")

    if init_lsbot.is_sleep:
        init_lsbot.run(ls_keypair.public_key)
    else:
        init_lsbot.restart(ls_keypair.public_key)

    return ls_keypair


@pytest.fixture()
def sol_spl_token_wallet(main_test_wallet: Keypair) -> PublicKey:
    new_keypair = Keypair()
    source_transfer_wallet = Keypair()
    Wallet(keypair=source_transfer_wallet).air_drop_sol(10)
    Wallet(keypair=new_keypair).create_native_spl_token_account(
        main_test_wallet, source_transfer_wallet, 10000
    )
    return new_keypair.public_key


@pytest.fixture()
def txt_sol_spl_token_wallet(
    init_ls_state_for_feature: Keypair, main_test_wallet: Keypair
) -> PublicKey:
    new_keypair = Keypair()
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )
    Wallet(keypair=new_keypair).create_spl_token_account(main_test_wallet, mint)
    return new_keypair.public_key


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
        )


@pytest.fixture(scope="session")
def ls_initialized_token_pair(main_test_wallet: Keypair, main_dex_config: DexConfig):
    """
    Initialize main dex token pair
    As authority and funder used main_test_wallet
    :return PairState pda address
    """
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


@pytest.fixture(scope="session", autouse=True)
def check_ls_state_version(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
):
    """
    Check Leveraged Staking program version
    """
    logger.info(f"Check Leveraged Staking program version is {cfg.ls_program_version}")

    ls_keypair = create_ls_state_account(main_test_wallet)

    LeverageStakingExecutor().init(
        ref_keys=ref_keys,
        strategy_config=strategy_config,
        ls_state=ls_keypair.public_key,
        funder_account=main_test_wallet.public_key,
    ).execute(fee_payer=main_test_wallet.public_key, signers=[main_test_wallet])

    account_info = Account(ls_keypair.public_key).get_info(LS_STATE_LAYOUT)
    program_version = bytearray(account_info["program_version"][:-3]).decode()
    if cfg.ls_program_version != program_version:
        raise Exception("Incorrect Leveraged Staking program version")
