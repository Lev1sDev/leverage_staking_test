import logging
import json
import toml
from typing import Tuple
from src.helpers import (
    PythAccount,
    Solend,
)
import pytest
from solana.keypair import Keypair

from config import cfg
from src import (
    entities,
)
from src.leverage_staking import address
from src.helpers import Wallet
from src.leverage_staking import LeverageStakingExecutor
from src.leverage_staking.utils import create_ls_state_account
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants as spl_constants
from spl.token.client import Token

logger = logging.getLogger(__name__)


@pytest.fixture(scope="module")
def init_ls_state_for_feature(
    ref_keys: entities.ReferentialKeys,
    strategy_config: entities.LeverageStakingConfigExternal,
    main_test_wallet: Keypair,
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

    return ls_keypair


@pytest.fixture(scope="module")
def native_sol_wallet(init_ls_state_for_feature: Keypair):
    amount = 100

    logger.info(f"Create sol wallet address (PDA) and airdrop {amount} lamports")

    native_sol_wallet = address.find_native_sol_wallet(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )

    client = Client(cfg.validator)
    client.request_airdrop(native_sol_wallet, amount)
    return native_sol_wallet


@pytest.fixture()
def txt_sol_spl_token_wallet(
    init_ls_state_for_feature: Keypair, main_test_wallet: Keypair
) -> PublicKey:
    client = Client(cfg.validator)
    mint = address.find_txt_sol_mint(
        init_ls_state_for_feature.public_key, cfg.ls_program.public_key
    )
    spl_wallet = Token(
        conn=client,
        pubkey=mint,
        program_id=spl_constants.TOKEN_PROGRAM_ID,
        payer=main_test_wallet
    ).create_account(owner=main_test_wallet.public_key)

    return spl_wallet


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


@pytest.fixture(scope="session")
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

        oracle_addr = cfg.spl_record
        solend_program = cfg.solend_program

        logger.info("Setup lending market")
        solend_lending_market = Solend(solend_program.public_key).setup_lending_market(
            oracle_addr=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        )

        logger.info("Creating spl sol token and wallet")
        spl_sol_token, spl_sol_wallet = initialize_spl_token(main_test_wallet)

        pyth_sol_data = PythAccount(
            price_seed="SOL_PRICE",
            product_seed="SOL_PRODUCT",
            ref_price=cfg.sol_ref_addr,
            ref_product=cfg.sol_ref_product,
            oracle_kp=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        ).config()

        logger.info("Creating sol reserve")
        solend_sol_reserve = Solend(solend_program.public_key).setup_reserve(
            lending_market=solend_lending_market,
            source=spl_sol_wallet,
            pyth_price=pyth_sol_data["price_addr"],
            pyth_product=pyth_sol_data["product_addr"],
            main_test_wallet_path=main_test_wallet_path,
        )

        logger.info("Creating spl st sol token and wallet")
        spl_st_sol_token, spl_st_sol_wallet = initialize_spl_token(main_test_wallet)

        pyth_st_sol_data = PythAccount(
            price_seed="STSOL_PRICE",
            product_seed="STSOL_PRODUCT",
            ref_price=cfg.st_sol_ref_addr,
            ref_product=cfg.st_sol_ref_product,
            oracle_kp=oracle_addr,
            main_test_wallet=main_test_wallet,
            main_test_wallet_path=main_test_wallet_path,
        ).config()

        logger.info("Creating st sol reserve")
        solend_st_sol_reserve = Solend(cfg.solend_program.public_key).setup_reserve(
            lending_market=solend_lending_market,
            source=spl_st_sol_wallet,
            pyth_price=pyth_sol_data["price_addr"],
            pyth_product=pyth_sol_data["product_addr"],
            main_test_wallet_path=main_test_wallet_path,
        )

        keys = entities.ReferentialKeys(
            solend_id=solend_program.public_key,
            solend_lending_market=solend_lending_market,
            solend_sol_reserve=solend_sol_reserve,
            solend_st_sol_reserve=solend_st_sol_reserve,
            pyth_st_sol_price=pyth_sol_data["price_addr"],
            pyth_sol_price=pyth_st_sol_data["price_addr"],
            st_sol_swap_queue=cfg.st_sol_swap_queue,
            ldo_swap_queue=cfg.ldo_swap_queue,
            lido_id=cfg.lido_id,
            lido_state=cfg.lido_state,
            st_sol_mint=spl_st_sol_token.pubkey,
            admin_authority=PublicKey(1),
        )

    logger.info(
        f"Referential Keys config:\n{json.dumps(keys.as_dict(), sort_keys=True, indent=4)}"
    )

    return keys


@pytest.fixture(scope="session")
def strategy_config() -> entities.LeverageStakingConfigExternal:
    return entities.LeverageStakingConfigExternal(
        ltv_low=600000000,
        ltv_high=700000000,
        ltv_max=800000000,
        profit_percent=20000000,
        deposit_fee=20000000,
        profit_calc_interval=10,
        swap_max_price_impact=500000000,
        gas_refill_max_rate=500000000,
        max_pool_value=100000000000,
    )
