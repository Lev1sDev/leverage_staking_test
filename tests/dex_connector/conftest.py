from io import StringIO
from typing import (
    Dict,
    Tuple,
)

import pytest
import yaml
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants as spl_constants
from spl.token.client import Token

from config import cfg
from src.dex_connector import address
from src.dex_connector.executor import DexConnectorExecutor
from src.entities import (
    DexConfig,
    DexSettings,
)


@pytest.fixture(autouse=True, scope="session")
def dex_configs() -> Dict[Tuple[PublicKey, PublicKey], DexConfig]:
    with open(cfg.dex_configs, "r") as f:
        # fix incorrect yml key format
        raw_data = f.read().strip().replace("[", "").replace("]", "")

        conf_data = yaml.safe_load(StringIO(raw_data))

    dex_configs = {}

    for token_pair, dex_conf_by_id in conf_data.items():
        mint_first, mint_second = token_pair.split(",")

        mint_first = PublicKey(mint_first.strip())
        mint_second = PublicKey(mint_second.strip())

        dex_configs[(mint_first, mint_second)] = DexConfig(
            mint_first=mint_first,
            mint_second=mint_second,
            pyth_price_feed=cfg.dex_pyth_price_feed,
            pyth_price_inverted=cfg.dex_pyth_price_inverted,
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


@pytest.fixture(autouse=True, scope="session")
def main_dex_config(
    dex_configs: Dict[Tuple[PublicKey, PublicKey], DexConfig]
) -> DexConfig:
    return dex_configs[
        (cfg.dex_primary_mint.public_key, cfg.dex_secondary_mint.public_key)
    ]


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

    return address.get_token_pair_state(
        program_id=DexConnectorExecutor.MAIN_PROGRAM_ID,
        market=dex_authority.public_key,
        mint_first=main_dex_config.mint_first,
        mint_second=main_dex_config.mint_second,
    )


@pytest.fixture(scope="module")
def dex_authority() -> Keypair:
    return Keypair.generate()


def prepare_spl_wallet(fee_payer: Keypair, mint_pk: PublicKey) -> PublicKey:
    mint = Token(
        conn=Client(cfg.validator),
        program_id=spl_constants.TOKEN_PROGRAM_ID,
        pubkey=mint_pk,
        payer=fee_payer,
    )

    wallet = mint.create_account(fee_payer.public_key)

    mint.mint_to(dest=wallet, amount=1000, mint_authority=fee_payer)

    return wallet


@pytest.fixture(scope="module")
def spl_source_wallet(
    main_test_wallet: Keypair, main_dex_config: DexConfig
) -> PublicKey:
    return prepare_spl_wallet(main_test_wallet, main_dex_config.mint_first)


@pytest.fixture(scope="module")
def spl_target_wallet(main_test_wallet: Keypair, main_dex_config: DexConfig):
    return prepare_spl_wallet(main_test_wallet, main_dex_config.mint_second)
