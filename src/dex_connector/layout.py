import copy
from typing import (
    Any,
    Dict,
)

import attr
from borsh_construct import (
    I128,
    U8,
    U16,
    U64,
    Bool,
    CStruct,
    Enum,
    TupleStruct,
    Vec,
)
from borsh_construct.core import TUPLE_DATA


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

DEX_INSTRUCTIONS_LAYOUT = ExtEnum(
    "InitializePair"
    / CStruct(
        "pyth_price_source" / PYTH_PRICE_SOURCE,
        "dex_configs" / Vec(DEX_CONFIG),
    ),
    "SetSwapConfig" / CStruct("dex_configs" / Vec(DEX_CONFIG)),
    "SetupSwap"
    / CStruct(
        "amount" / U64,
        "price_impact" / I128,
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
    "pyth_price_feeds" / TupleStruct(U8[32], U8[32]),
    "future_padding" / U8[269],
    "program_version" / U8,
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

SWAP_REQUEST_LAYOUT = CStruct(
    "owner" / U8[32],
    "target_wallet" / U8[32],
    "created_at" / U64,  # solana_program::clock::Slot
    "amount_to_swap" / U64,
    "remaining_amount" / U64,
    "swapped_amount" / U64,
    "price_impact" / I128,
)

SWAP_QUEUE_LAYOUT = CStruct(
    "version" / U8,
    "magic" / U8[2],
    "full" / U8,
    "start" / U16,
    "end" / U16,
    "future_padding" / U8[40],
    "data" / SWAP_REQUEST_LAYOUT[91],
)
