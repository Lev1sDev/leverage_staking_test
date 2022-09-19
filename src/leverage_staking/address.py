from solana.publickey import PublicKey
from spl.token import constants as spl_constants

TXT_SOL_MINT_SEED = b"0XTM"
NATIVE_SOL_WALLET_SEED = b"1NAW"
SPL_TOKEN_SOL_WALLET_SEED = b"2STW"
ST_SOL_WALLET_SEED = b"3STW"
CST_SOL_WALLET_SEED = b"4CSW"
TXT_SOL_WALLET_SEED = b"5TXW"
UNWRAP_SOL_WALLET_SEED = b"6UNW"
OBLIGATION_SEED = b"7OBL"
SWAP_QUEUE_SEED = b"SWAP_QUEUE"


def swap_queue(
    program_id: PublicKey,
    market: PublicKey,
    source_mint: PublicKey,
    target_mint: PublicKey,
) -> PublicKey:
    return PublicKey.find_program_address(
        [SWAP_QUEUE_SEED, bytes(market), bytes(source_mint), bytes(target_mint)],
        program_id,
    )[0]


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
    return swap_queue(
        program_id=dex_connector_id,
        market=admin_authority,
        source_mint=st_sol_mint,
        target_mint=spl_constants.WRAPPED_SOL_MINT,
    )


def find_ldo_sol_to_sol_swap_queue(
    admin_authority: PublicKey, dex_connector_id: PublicKey, ldo_mint: PublicKey
) -> PublicKey:
    return swap_queue(
        program_id=dex_connector_id,
        market=admin_authority,
        source_mint=ldo_mint,
        target_mint=spl_constants.WRAPPED_SOL_MINT,
    )
