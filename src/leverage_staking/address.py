from solana.publickey import PublicKey
from spl.token import constants as spl_constants

from src.dex_connector.address import (
    get_program_wallet,
    get_swap_queue,
)

TXT_SOL_MINT_SEED = b"0XTM"
NATIVE_SOL_WALLET_SEED = b"1NAW"
SPL_TOKEN_SOL_WALLET_SEED = b"2STW"
ST_SOL_WALLET_SEED = b"3STW"
CST_SOL_WALLET_SEED = b"4CSW"
TXT_SOL_WALLET_SEED = b"5TXW"
UNWRAP_SOL_WALLET_SEED = b"6UNW"
OBLIGATION_SEED = b"7OBL"
C_SOL_WALLET_SEED = b"8CSO"
MINT_AUTHORITY = b"mint_authority"
RESERVE_ACCOUNT = b"reserve_account"


def find_txt_sol_mint(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    seed = [bytes(ls_state), TXT_SOL_MINT_SEED]
    return PublicKey.find_program_address(seed, program_id)[0]


def find_txt_sol_mint_authority(
    txt_sol_mint: PublicKey, program_id: PublicKey
) -> PublicKey:
    return PublicKey.find_program_address([bytes(txt_sol_mint)], program_id)[0]


def find_st_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), ST_SOL_WALLET_SEED], program_id
    )[0]


def find_operational_authority(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address([bytes(ls_state)], program_id)[0]


def find_native_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), NATIVE_SOL_WALLET_SEED], program_id
    )[0]


def find_spl_token_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), SPL_TOKEN_SOL_WALLET_SEED], program_id
    )[0]


def find_cst_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), CST_SOL_WALLET_SEED], program_id
    )[0]


def find_txt_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), TXT_SOL_WALLET_SEED], program_id
    )[0]


def find_obligation(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), OBLIGATION_SEED], program_id
    )[0]


def find_st_sol_to_sol_swap_queue(
    admin_authority: PublicKey, dex_connector_id: PublicKey, st_sol_mint: PublicKey
) -> PublicKey:
    return get_swap_queue(
        program_id=dex_connector_id,
        market=admin_authority,
        source_mint=st_sol_mint,
        target_mint=spl_constants.WRAPPED_SOL_MINT,
    )


def find_ldo_sol_to_sol_swap_queue(
    admin_authority: PublicKey, dex_connector_id: PublicKey, ldo_mint: PublicKey
) -> PublicKey:
    return get_swap_queue(
        program_id=dex_connector_id,
        market=admin_authority,
        source_mint=ldo_mint,
        target_mint=spl_constants.WRAPPED_SOL_MINT,
    )


def find_lending_authority(
    lending_market: PublicKey, bump_seed: int, lending_program_id: PublicKey
) -> PublicKey:
    seed = [bytes(lending_market), bytes([bump_seed])]
    return PublicKey.create_program_address(seed, lending_program_id)


def find_dex_connector_wallet(
    dex_con_setup_owner: PublicKey,
    dex_connector_id: PublicKey,
    mint: PublicKey,
    other_mint: PublicKey,
) -> PublicKey:
    return get_program_wallet(dex_connector_id, dex_con_setup_owner, mint, other_mint)


def find_st_sol_mint_authority(
    lido_state: PublicKey, lido_program: PublicKey
) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(lido_state), MINT_AUTHORITY], lido_program
    )[0]


def find_lido_reserve(lido_state: PublicKey, lido_program: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(lido_state), RESERVE_ACCOUNT], lido_program
    )[0]


def find_unwrap_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), UNWRAP_SOL_WALLET_SEED], program_id
    )[0]


def find_c_sol_wallet(ls_state: PublicKey, program_id: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        [bytes(ls_state), C_SOL_WALLET_SEED], program_id
    )[0]
