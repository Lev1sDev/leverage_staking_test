import logging

import pytest
from borsh_construct import (
    U8,
    CStruct,
)
from construct import ConstructError
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from solana.utils.helpers import decode_byte_string

from config import cfg
from src.dex_connector import address
from src.dex_connector.layout import DEX_STATE_LAYOUT
from src.entities import DexConfig

from .conftest import call

logger = logging.getLogger(__name__)


def test_success_transaction(
    main_dex_config: DexConfig, main_test_wallet: Keypair
):
    """
    InitializePair state with correct params
    Given
        - Token pair mints
        - Correct dex config (Getting from dex-config.yml on host)
        - Test wallet (fee payer)
    When
        - When send InitializePair instruction with correct params
    Then
        - Transaction succeed and returned correct signature
    """
    dex_authority = Keypair.generate()

    call(
        main_test_wallet=main_test_wallet,
        authority=dex_authority,
        market=dex_authority.public_key,
        config=main_dex_config,
    )


def test_account_state_data(
    main_dex_config: DexConfig, main_test_wallet: Keypair
):
    """
    Check account state data after initialized account
    Given
        - Token pair mints
        - Correct dex config (Getting from dex-config.yml on host)
        - Test wallet (fee payer)
    When
        - Send InitializePair instruction
        - Get token pair state account
        - Parse token pair state account
    Then
        - Account state data success parsed
    """

    dex_authority = Keypair.generate()

    call(
        main_test_wallet=main_test_wallet,
        config=main_dex_config,
        authority=dex_authority,
        market=dex_authority.public_key,
    )

    token_pair = address.get_token_pair_state(
        program_id=cfg.dex_program.public_key,
        mint_first=main_dex_config.primary_mint,
        mint_second=main_dex_config.secondary_mint,
        market=dex_authority.public_key,
    )

    resp = Client(cfg.validator).get_account_info(token_pair)

    assert resp["result"]["value"]["data"] is not None, "Account data is empty"

    data = decode_byte_string(resp["result"]["value"]["data"][0])
    try:
        DEX_STATE_LAYOUT.parse(data)
    except ConstructError as exc:
        assert False, f"Account has incorrect structure\n {exc}"


@pytest.mark.parametrize(
    "name,value",
    [
        ("single_swap_vol", 100000000),
        ("slots_to_relax", 1),
    ],
)
def test_check_dex_settings(initialized_token_pair: PublicKey, name: str, value: int):
    """
    Check dex config values in token pair state
    Given
        - Token pair mints
        - Correct dex config (Getting from dex-config.yml on host)
        - Test wallet (fee payer)
    When
        - Send InitializePair instruction
        - Get token pair state account
        - Parse token pair state account
        - Get first dex settings
    Then
        - Current value must be correct
    """
    logger.info(f"Check {name} value in token pair state: value - {value}")

    resp = Client(cfg.validator).get_account_info(initialized_token_pair)
    data = DEX_STATE_LAYOUT.parse(
        decode_byte_string(resp["result"]["value"]["data"][0])
    )

    assert getattr(data.dexs[0], name) == value
