from solana.publickey import PublicKey


SWAP_QUEUE_SEED = b"SWAP_QUEUE"


def swap_queue(
    program_id: PublicKey, market: PublicKey, source_mint: PublicKey,
    target_mint: PublicKey,
) -> PublicKey:
    return PublicKey.find_program_address(
        [
            SWAP_QUEUE_SEED, bytes(market),
            bytes(source_mint), bytes(target_mint)
        ],
        program_id
    )[0]
