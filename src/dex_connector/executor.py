from solana.keypair import Keypair
from solana.publickey import PublicKey

from config import cfg
from src.dex_connector import (
    address,
    layout,
)
from src.dex_connector.entities import (
    InitializePairParams,
    SetSwapConfigParams,
    SetupSwapParams,
)
from src.entities import DexConfig
from src.executor import BaseExecutor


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
            mint_first=config.mint_first,
            mint_second=config.mint_second,
            program_id=self.MAIN_PROGRAM_ID,
            market=market,
        )

        swap_queue_a = address.get_swap_queue(
            self.MAIN_PROGRAM_ID, authority, config.mint_first, config.mint_second
        )
        swap_queue_b = address.get_swap_queue(
            self.MAIN_PROGRAM_ID, authority, config.mint_second, config.mint_first
        )
        program_wallet_a = address.get_program_wallet(
            self.MAIN_PROGRAM_ID, authority, config.mint_first, config.mint_second
        )
        program_wallet_b = address.get_program_wallet(
            self.MAIN_PROGRAM_ID, authority, config.mint_second, config.mint_first
        )

        self._append_instruction(
            "InitializePair",
            acc_keys=InitializePairParams(
                funder=main_test_wallet,
                authority=authority,
                mint_a=config.mint_first,
                mint_b=config.mint_second,
                pair_state=pair_state,
                swap_queue_a=swap_queue_a,
                swap_queue_b=swap_queue_b,
                program_wallet_a=program_wallet_a,
                program_wallet_b=program_wallet_b,
            ),
            data=dict(
                pyth_price_feed=bytes(config.pyth_price_feed),
                pyth_price_inverted=config.pyth_price_inverted,
                dex_configs=[
                    {
                        "dex_id": dex_s.get_dex_index(),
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
            mint_first=config.mint_first,
            mint_second=config.mint_second,
            market=authority,
        )

        self._append_instruction(
            "SetSwapConfig",
            acc_keys=SetSwapConfigParams(authority=authority, pair_state=pair_state),
            data=dict(
                dex_configs=[
                    {
                        "dex_id": dex_s.get_dex_index(),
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
        amount: int,
        price_impact: float,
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
                    config.mint_first,
                    config.mint_second,
                ),
                swap_queue=address.get_swap_queue(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    config.mint_first,
                    config.mint_second,
                ),
                program_wallet=address.get_program_wallet(
                    self.MAIN_PROGRAM_ID,
                    authority,
                    config.mint_first,
                    config.mint_second,
                ),
                source_wallet=source_wallet,
                target_wallet=target_wallet,
                owner=owner,
            ),
            data={"amount": amount, "price_impact": price_impact},
        )

        return self

    def cancel_swap(self):
        pass

    def claim_swap(self):
        pass

    def make_swap_progress(self):
        pass
