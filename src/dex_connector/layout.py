import copy
from typing import (
    Any,
    Dict,
)

import attr
from borsh_construct import (
    I32,
    I128,
    U8,
    U16,
    U64,
    U128,
    Bool,
    CStruct,
    Enum,
    Option,
    TupleStruct,
    Vec,
)

TUPLE_DATA = "tuple_data"


class ExtEnum(Enum):
    def _encode(self, obj: Any, context, path) -> Dict[str, Any]:
        cp_obj = copy.deepcopy(obj)
        index = obj.index

        related_enums = {}

        for k, val in vars(obj).items():
            if hasattr(val, "index"):
                delattr(cp_obj, k)
                related_enums[k] = val

        as_dict = attr.asdict(obj)
        as_dict.update(**related_enums)

        if as_dict:
            try:
                to_build = as_dict[TUPLE_DATA]
            except KeyError:
                to_build = as_dict
        else:
            to_build = None
        return {self._index_key: index, self._value_key: to_build}


DEX_PARAMS = CStruct("single_swap_vol" / U64, "slots_to_relax" / U64)
DEX_CONFIG = CStruct("id" / U8, "params" / DEX_PARAMS)
PYTH_PRICE_PARAMS = CStruct("feed" / U8[32], "is_inverted" / Bool)
PYTH_PRICE_SOURCE = ExtEnum(
    "Direct" / CStruct("a_to_b" / PYTH_PRICE_PARAMS),
    "Indirect" / CStruct("a_to_x" / PYTH_PRICE_PARAMS, "b_to_x" / PYTH_PRICE_PARAMS),
    enum_name="PythPriceSource",
)
REQUEST_SELECTION = ExtEnum(
    "First",
    "Id",
    "Ids",
    "All",
    enum_name="RequestSelection",
)
PRICE_LIMIT = ExtEnum(
    "Unlimited",
    "PriceWithImpact" / CStruct("price" / Option(I128), "impact" / I128),
    "MinimumPrice",
    "MinTargetAmount",
    enum_name="PriceLimit",
)

DEX_INSTRUCTIONS_LAYOUT = ExtEnum(
    "InitializePair"
    / CStruct(
        "pyth_price_source" / PYTH_PRICE_SOURCE,
        "dex_configs" / Vec(DEX_CONFIG),
    ),
    "SetSwapConfig" / CStruct("dex_configs" / Vec(DEX_CONFIG)),
    "SetupSwap"
    / CStruct(
        "id" / U64,
        "amount" / U64,
        "single_swap_vol" / Option(U64),
        "price_limit" / PRICE_LIMIT,
    ),
    "ModifySwap",
    "CancelSwap" / CStruct("selection" / REQUEST_SELECTION),
    "ClaimSwap" / CStruct("selection" / REQUEST_SELECTION),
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
    "pyth_price_feeds" / TupleStruct(U8[32], U8[32]),
    "future_padding" / U8[259],
    "program_version" / U8[10],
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

PRICE_LIMIT_LAYOUT = CStruct(
    "mode" / U8,
    "future_padding" / U8[7],
    "data" / U8[32],
)

SWAP_REQUEST_LAYOUT = CStruct(
    "id" / U64,
    "owner" / U8[32],
    "target_wallet" / U8[32],
    "created_at" / U64,  # solana_program::clock::Slot
    "amount_to_swap" / U64,
    "remaining_amount" / U64,
    "swapped_amount" / U64,
    "single_swap_vol" / U64,
    "price_limit" / PRICE_LIMIT_LAYOUT,
)

SWAP_QUEUE_LAYOUT = CStruct(
    "version" / U8,
    "magic" / U8[2],
    "full" / U8,
    "start" / U16,
    "end" / U16,
    "future_padding" / U8[40],
    "data" / SWAP_REQUEST_LAYOUT[67],
    "future_padding2" / U8[8],
)

WHIRLPOOL_STATE_LAYOUT = CStruct(
    "whirlpools_config" / U8[32],
    "whirlpool_bump" / U8[1],
    "tick_spacing" / U16,
    "tick_spacing_seed" / U8[2],
    "fee_rate" / U16,
    "protocol_fee_rate" / U16,
    "liquidity" / U128,
    "sqrt_price" / U128,
    "tick_current_index" / I32,
    "protocol_fee_owed_a" / U64,
    "protocol_fee_owed_b" / U64,
    "token_mint_a" / U8[32],
    "token_vault_a" / U8[32],
    "fee_growth_global_a" / U128,
    "token_mint_b" / U8[32],
    "token_vault_b" / U8[32],
    "fee_growth_global_b" / U128,
    "reward_last_updated_timestamp" / U64,
    "reward_infos"
    / CStruct(
        "mint" / U8[32],
        "vault" / U8[32],
        "authority" / U8[32],
        "emissions_per_second_x64" / U128,
        "growth_global_x64" / U128,
    )[3],
)
