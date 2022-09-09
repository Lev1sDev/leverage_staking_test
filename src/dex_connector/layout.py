from borsh_construct import (
    U8,
    U16,
    U64,
    Bool,
    CStruct,
    Enum,
    Vec,
)

dex_params = CStruct(
    "single_swap_vol" / U16, "relax_time" / U8, "_future_padding" / U8[1]
)

dex_config = CStruct("dex_id" / U8, "_future_padding" / U8[1], "params" / dex_params)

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
