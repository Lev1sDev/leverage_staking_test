import logging
import time

from solana.publickey import PublicKey
from spl.token.instructions import get_associated_token_address

from config import cfg
from src.dex_connector import (
    address,
    layout,
)
from src.dex_connector.entities import (
    CancelSwapParams,
    ClaimSwapParams,
    InitializePairParams,
    MakeSwapProgressParams,
    SetSwapConfigParams,
    SetupSwapParams,
)
from src.dex_connector.layout import (
    DEX_STATE_LAYOUT,
    PRICE_LIMIT,
    PYTH_PRICE_SOURCE,
    REQUEST_SELECTION,
    SWAP_QUEUE_LAYOUT,
    WHIRLPOOL_STATE_LAYOUT,
)
from src.entities import DexConfig
from src.executor import BaseExecutor
from src.helpers import Account

logger = logging.getLogger(__name__)


class DexConnectorExecutor(BaseExecutor):
    CONTRACT_LAYOUT = layout.DEX_INSTRUCTIONS_LAYOUT
    MAIN_PROGRAM_ID = cfg.dex_program.public_key

    def initialize_pair(
        self,
        main_test_wallet: PublicKey,
        config: DexConfig,
        market: PublicKey = None,
        authority: PublicKey = None,
    ):
        market = market or main_test_wallet
        authority = authority or main_test_wallet

        pair_state = address.get_token_pair_state(
            mint_first=config.primary_mint,
            mint_second=config.secondary_mint,
            program_id=self.MAIN_PROGRAM_ID,
            market=market,
        )

        swap_queue_a = address.get_swap_queue(
            self.MAIN_PROGRAM_ID, authority, config.primary_mint, config.secondary_mint
        )
        swap_queue_b = address.get_swap_queue(
            self.MAIN_PROGRAM_ID, authority, config.secondary_mint, config.primary_mint
        )
        program_wallet_a = address.get_program_wallet(
            self.MAIN_PROGRAM_ID, authority, config.primary_mint, config.secondary_mint
        )
        program_wallet_b = address.get_program_wallet(
            self.MAIN_PROGRAM_ID, authority, config.secondary_mint, config.primary_mint
        )

        self._append_instruction(
            "InitializePair",
            acc_keys=InitializePairParams(
                funder=main_test_wallet,
                authority=authority,
                mint_a=config.primary_mint,
                mint_b=config.secondary_mint,
                pair_state=pair_state,
                swap_queue_a=swap_queue_a,
                swap_queue_b=swap_queue_b,
                program_wallet_a=program_wallet_a,
                program_wallet_b=program_wallet_b,
            ),
            data=dict(
                pyth_price_source=PYTH_PRICE_SOURCE.enum.Indirect(
                    a_to_x={
                        "feed": bytes(cfg.dex_primary_pyth_feed),
                        "is_inverted": False,
                    },
                    b_to_x={
                        "feed": bytes(cfg.dex_secondary_pyth_feed),
                        "is_inverted": False,
                    },
                ),
                dex_configs=[
                    {
                        "id": dex_s.get_dex_index(),
                        "params": {
                            "single_swap_vol": dex_s.single_swap_vol,
                            "slots_to_relax": dex_s.slots_to_relax,
                        },
                    }
                    for dex_s in config.dex_settings
                ],
            ),
        )

        return self

    def set_swap_config(self, authority: PublicKey, config: DexConfig):
        pair_state = address.get_token_pair_state(
            self.MAIN_PROGRAM_ID,
            mint_first=config.primary_mint,
            mint_second=config.secondary_mint,
            market=authority,
        )

        self._append_instruction(
            "SetSwapConfig",
            acc_keys=SetSwapConfigParams(authority=authority, pair_state=pair_state),
            data=dict(
                dex_configs=[
                    {
                        "id": dex_s.get_dex_index(),
                        "params": {
                            "single_swap_vol": dex_s.single_swap_vol,
                            "slots_to_relax": dex_s.slots_to_relax,
                        },
                    }
                    for dex_s in config.dex_settings
                ]
            ),
        )

        return self

    def setup_swap(
        self,
        swap_id: int,
        single_swap_vol: int,
        amount: float,
        price: int,
        impact: float,
        config: DexConfig,
        source_wallet: PublicKey,
        target_wallet: PublicKey,
        authority: PublicKey,
        owner: PublicKey,
    ):
        self._append_instruction(
            "SetupSwap",
            acc_keys=SetupSwapParams(
                pair_state=address.get_token_pair_state(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    config.primary_mint,
                    config.secondary_mint,
                ),
                swap_queue=address.get_swap_queue(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    config.primary_mint,
                    config.secondary_mint,
                ),
                program_wallet=address.get_program_wallet(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    config.primary_mint,
                    config.secondary_mint,
                ),
                source_wallet=source_wallet,
                target_wallet=target_wallet,
                owner=owner,
            ),
            data=dict(
                id=swap_id,
                amount=int(amount * 10**9),
                single_swap_vol=single_swap_vol,
                price_limit=PRICE_LIMIT.enum.PriceWithImpact(
                    price=price,
                    impact=int(impact * 10**9),
                ),
            ),
        )

        return self

    def cancel_swap(self, dex_config: DexConfig, authority: PublicKey):
        self._append_instruction(
            "CancelSwap",
            acc_keys=CancelSwapParams(
                pair_state=address.get_token_pair_state(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.primary_mint,
                    dex_config.secondary_mint,
                ),
                source_program_wallet=address.get_program_wallet(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.primary_mint,
                    dex_config.secondary_mint,
                ),
                target_program_wallet=address.get_program_wallet(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.secondary_mint,
                    dex_config.primary_mint,
                ),
                swap_queue=address.get_swap_queue(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.primary_mint,
                    dex_config.secondary_mint,
                ),
                source_wallet=get_associated_token_address(
                    dex_config.mint_owner.public_key, dex_config.primary_mint
                ),
                target_wallet=get_associated_token_address(
                    dex_config.mint_owner.public_key, dex_config.secondary_mint
                ),
                owner=dex_config.mint_owner.public_key,
            ),
            data=dict(selection=REQUEST_SELECTION.enum.First()),
        )

        return self

    def claim_swap(self, dex_config: DexConfig, authority: PublicKey):
        self._append_instruction(
            "ClaimSwap",
            acc_keys=ClaimSwapParams(
                pair_state=address.get_token_pair_state(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.primary_mint,
                    dex_config.secondary_mint,
                ),
                swap_queue=address.get_swap_queue(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.primary_mint,
                    dex_config.secondary_mint,
                ),
                program_wallet=address.get_program_wallet(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    dex_config.secondary_mint,
                    dex_config.primary_mint,
                ),
                target_wallet=get_associated_token_address(
                    dex_config.mint_owner.public_key, dex_config.secondary_mint
                ),
            ),
            data=dict(selection=REQUEST_SELECTION.enum.First()),
        )

        return self

    def make_swap_progress(
        self,
        dex_config: DexConfig,
        authority: PublicKey,
        whirlpool_account: PublicKey,
        whirlpool_program: PublicKey,
    ):

        source_mint = dex_config.primary_mint
        target_mint = dex_config.secondary_mint

        pair_state_pk = address.get_token_pair_state(
            self.MAIN_PROGRAM_ID,
            authority,
            source_mint,
            target_mint,
        )

        pair_state_data = Account(public_key=pair_state_pk).get_info(DEX_STATE_LAYOUT)
        pyth_price_feeds = pair_state_data.pyth_price_feeds

        whirlpool_data = Account(public_key=whirlpool_account).get_info(
            WHIRLPOOL_STATE_LAYOUT, is_anchor=True
        )

        token_mint_a = PublicKey(whirlpool_data.token_mint_a)
        token_mint_b = PublicKey(whirlpool_data.token_mint_b)

        if source_mint == token_mint_a:
            whirlpool_a_to_b = True
        elif source_mint == token_mint_b and target_mint == token_mint_a:
            whirlpool_a_to_b = False
        else:
            raise Exception("Invalid whirlpool")

        whirlpool_tick_arrays = address.get_tick_arrays_for_swap(
            whirlpool_data.tick_current_index,
            whirlpool_data.tick_spacing,
            whirlpool_a_to_b,
            whirlpool_program,
            whirlpool_account,
        )

        # for i, tick_acc_pk in enumerate(whirlpool_tick_arrays):
        #     Account(public_key=tick_acc_pk).get_info(WHIRLPOOL_STATE_LAYOUT, is_anchor=True)
        #     offset = -i if whirlpool_a_to_b else i
        #     idx = address.get_start_tick_index(
        #         whirlpool_data.tick_current_index,
        #         whirlpool_data.tick_spacing,
        #         offset,
        #     )
        #     assert tick_acc_pk == idx

        self._append_instruction(
            "MakeSwapProgress",
            acc_keys=MakeSwapProgressParams(
                pair_state=address.get_token_pair_state(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    source_mint,
                    target_mint,
                ),
                swap_queue=address.get_swap_queue(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    source_mint,
                    target_mint,
                ),
                source_program_wallet=address.get_program_wallet(
                    program_id=self.MAIN_PROGRAM_ID,
                    market=authority,
                    mint=source_mint,
                    other_mint=target_mint,
                ),
                target_program_wallet=address.get_program_wallet(
                    program_id=self.MAIN_PROGRAM_ID,
                    market=authority,
                    mint=target_mint,
                    other_mint=source_mint,
                ),
                pyth_price_feed1=PublicKey(pyth_price_feeds[0]),
                pyth_price_feed2=PublicKey(pyth_price_feeds[1]),
                whirlpool=whirlpool_account,
                whirlpool_wallet_a=PublicKey(whirlpool_data.token_vault_a),
                whirlpool_wallet_b=PublicKey(whirlpool_data.token_vault_b),
                whirlpool_tick_array_0=whirlpool_tick_arrays[0],
                whirlpool_tick_array_1=whirlpool_tick_arrays[1],
                whirlpool_tick_array_2=whirlpool_tick_arrays[2],
                whirlpool_oracle=address.get_oracle(
                    whirlpool_program, whirlpool_account
                ),
                whirlpool_program=whirlpool_program,
            ),
            data={},
        )

        return self
