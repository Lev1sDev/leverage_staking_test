from typing import Tuple

from solana.publickey import PublicKey

TOKEN_PAIR_STATE_SEED = b"TOKEN_PAIR_STATE"
SWAP_QUEUE_SEED = b"SWAP_QUEUE"
WALLET_SEED = b"WALLET"


def mints_seeds_ordered(
    mint_first: PublicKey, mint_second: PublicKey
) -> Tuple[PublicKey, PublicKey, bool]:
    return (
        (mint_second, mint_first, True)
        if len(str(mint_first)) > len(str(mint_second))
        else (mint_first, mint_second, False)
    )


def get_token_pair_state(
    program_id: PublicKey,
    market: PublicKey,
    mint_first: PublicKey,
    mint_second: PublicKey,
) -> PublicKey:
    mint_1, mint_2, _ = mints_seeds_ordered(mint_first, mint_second)

    return PublicKey.find_program_address(
        [
            TOKEN_PAIR_STATE_SEED,
            bytes(market),
            bytes(mint_1),
            bytes(mint_2),
        ],
        program_id,
    )[0]


def get_swap_queue(
    program_id: PublicKey,
    market: PublicKey,
    source_mint: PublicKey,
    target_mint: PublicKey,
) -> PublicKey:
    return PublicKey.find_program_address(
        [
            SWAP_QUEUE_SEED,
            bytes(market),
            bytes(source_mint),
            bytes(target_mint),
        ],
        program_id,
    )[0]


def get_program_wallet(
    program_id: PublicKey,
    market: PublicKey,
    mint: PublicKey,
    other_mint: PublicKey,
) -> PublicKey:
    return PublicKey.find_program_address(
        [
            WALLET_SEED,
            bytes(market),
            bytes(mint),
            bytes(other_mint),
        ],
        program_id,
    )[0]
