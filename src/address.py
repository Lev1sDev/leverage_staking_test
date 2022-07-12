from solana.publickey import PublicKey

from config import cfg

TXT_SOL_MINT_SEED = list(b"TXT")
QUEUE_AUTHORITY_SEED = list(b"QUEUE")
ST_SOL_WALLET_SEED = list(b"STSW")
SOL_WALLET_SEED = "SW"
TXT_SOL_WALLET_SEED = list(b"TXTWS")


def find_txt_sol_mint() -> PublicKey:
    return PublicKey.find_program_address(
        TXT_SOL_MINT_SEED, cfg.leverage_staking_statem
    )[0]


def find_txt_sol_mint_authority() -> PublicKey:
    return PublicKey.find_program_address(cfg.txt_sol_mint_account, cfg.program_id)[0]


def find_st_sol_wallet() -> PublicKey:
    return PublicKey.find_program_address(
        ST_SOL_WALLET_SEED, cfg.leverage_staking_state
    )[0]


def find_operational_authority() -> PublicKey:
    return PublicKey.find_program_address(cfg.leverage_staking_state, cfg.program_id)[0]


def create_sol_wallet_addr(operational_authority: PublicKey) -> PublicKey:
    return PublicKey.create_with_seed(
        operational_authority, SOL_WALLET_SEED, cfg.program_id
    )


def find_txt_sol_wallet():
    return PublicKey.find_program_address(
        cfg.leverage_staking_state + TXT_SOL_WALLET_SEED, cfg.program_id
    )
