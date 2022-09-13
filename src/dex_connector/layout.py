from borsh_construct import (
    U8,
    U64,
    Bool,
    CStruct,
    Enum,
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
