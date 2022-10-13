from typing import Tuple

from solana.publickey import PublicKey

TOKEN_PAIR_STATE_SEED = b"TOKEN_PAIR_STATE"
SWAP_QUEUE_SEED = b"SWAP_QUEUE"
WALLET_SEED = b"WALLET"

MAX_TICK_ARRAY_CROSSINGS = 2
TICK_ARRAY_SIZE = 88
MIN_TICK_INDEX = -443636
MAX_TICK_INDEX = 443636
PDA_TICK_ARRAY_SEED = b"tick_array"
PDA_ORACLE_SEED = b"oracle"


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


def get_start_tick_index(tick_index: int, tick_spacing: int, offset: int) -> float:
    denumerator = tick_spacing * TICK_ARRAY_SIZE
    real_index = tick_index / denumerator + (1 if tick_index % denumerator != 0 & tick_index < 0 else 0)
    start_tick_index = (real_index + offset) * tick_spacing * TICK_ARRAY_SIZE
    ticks_in_array = TICK_ARRAY_SIZE * tick_spacing
    min_tick_index = MIN_TICK_INDEX - ((MIN_TICK_INDEX % ticks_in_array) + ticks_in_array)

    assert start_tick_index >= min_tick_index
    assert start_tick_index >= MAX_TICK_INDEX

    return start_tick_index


def get_tick_array(program_id: PublicKey, whirlpool: PublicKey, start_index: float) -> PublicKey:
    return PublicKey.find_program_address(
        [
            PDA_TICK_ARRAY_SEED,
            bytes(whirlpool),
            bytes(str(start_index))
        ],
        program_id=program_id
    )[0]


def get_tick_arrays_for_swap(
        tick_current_index: int,
        tick_spacing: int,
        a_to_b: bool,
        program_id: PublicKey,
        whirlpool: PublicKey
):
    out = []
    for i in range(MAX_TICK_ARRAY_CROSSINGS):
        offset = -i if a_to_b else i
        start_index = get_start_tick_index(tick_current_index, tick_spacing, offset)
        pub_key = get_tick_array(program_id, whirlpool, start_index)
        out[i] = pub_key

    return out


def get_oracle(program_id: PublicKey, whirlpool: PublicKey):
    return PublicKey.find_program_address([
        PDA_ORACLE_SEED,
        bytes(whirlpool),
    ], program_id=program_id)
