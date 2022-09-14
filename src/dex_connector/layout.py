from borsh_construct import (
    U8,
    U16,
    U64,
    Bool,
    CStruct,
    Enum,
    TupleStruct,
    Vec,
)

dex_params = CStruct("single_swap_vol" / U64, "slots_to_relax" / U64)

dex_config = CStruct("dex_id" / U8, "params" / dex_params)

DEX_INSTRUCTIONS_LAYOUT = Enum(
    "InitializePair"
    / CStruct(
        "pyth_price_feed" / U8[32],
        "pyth_price_inverted" / Bool,
        "dex_configs" / Vec(dex_config),
    ),
    "SetSwapConfig" / CStruct("dex_configs" / Vec(dex_config)),
    "SetupSwap"
    / CStruct(
        "amount" / U64,
        "price_impact" / U64,
    ),
    "CancelSwap",
    "ClaimSwap",
    "MakeSwapProgress",
    enum_name="DexConnectorInstruction",
)

DEX_STATE_LAYOUT = CStruct(
    "version" / U8,
    "magic" / U8[2],
    "flags" / U8,
    "mints" / TupleStruct(U8[32], U8[32]),
    "queue_bumps" / U8[2],
    "wallet_bumps" / U8[2],
    "bump" / U8,
    "authority" / U8[32],
    "pyth_price_feed" / U8[32],
    "future_padding" / U8[301],
    "dexs_len" / U16,
    "dexs"
    / CStruct(
        "id" / U8,
        "future_padding1" / U8[7],
        "slots_to_relax" / U64,
        "last_swap_slot" / U64,
        "single_swap_vol" / U64,
        "future_padding2" / U8[24],
    )[175],
)
