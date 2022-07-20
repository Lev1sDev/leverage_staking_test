from solana.publickey import PublicKey

from config import cfg

TXT_SOL_MINT_SEED = list(b"TXTM")
ST_SOL_WALLET_SEED = list(b"STSW")
TXT_SOL_WALLET_SEED = list(b"TXTWS")
OBLIGATION_SEED = list(b"OBLG")
SOL_WALLET_SEED = "SW"


def find_txt_sol_mint(leverage_staking_state: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        list(bytes(leverage_staking_state)) + TXT_SOL_MINT_SEED, cfg.leverage_staking_state
    )[0]


def find_txt_sol_mint_authority(txt_sol_mint: PublicKey) -> PublicKey:
    seed_txt_sol_mint = list(bytes(txt_sol_mint))
    return PublicKey.find_program_address(seed_txt_sol_mint, cfg.program_id)[0]


def find_st_sol_wallet(leverage_staking_state: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        list(bytes(leverage_staking_state)) + ST_SOL_WALLET_SEED, cfg.program_id
    )[0]


def find_operational_authority(leverage_staking_state: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(list(bytes(leverage_staking_state)), cfg.program_id)[0]


def create_sol_wallet_addr(operational_authority: PublicKey) -> PublicKey:
    return PublicKey.create_with_seed(
        operational_authority, SOL_WALLET_SEED, cfg.program_id
    )


def find_txt_sol_wallet(leverage_staking_state: PublicKey):
    return PublicKey.find_program_address(
        list(bytes(leverage_staking_state)) + TXT_SOL_WALLET_SEED, cfg.program_id
    )


def find_obligation(leverage_staking_state: PublicKey) -> PublicKey:
    return PublicKey.find_program_address(
        list(bytes(leverage_staking_state)) + OBLIGATION_SEED, cfg.program_id
    )[0]
