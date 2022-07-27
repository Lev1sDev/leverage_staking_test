from typing import (
    Dict,
    Tuple,
)

from solana.publickey import PublicKey
from solana.system_program import SYS_PROGRAM_ID
from spl.token import constants as spl_consts

from config import cfg
from src import (
    address,
    entities,
)
from src.executors.base import BaseExecutor
from src.instructions import ls_instructions


class LeverageStakingExecutor(BaseExecutor):
    """
    Execute Leverage staking smart contract instructions
    """

    INSTRUCTION_ENUM = ls_instructions

    def init(
        self,
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
        la_state: PublicKey,
        founder: PublicKey,
    ):
        """
        First stage to initialize program instance.
        @param la_state: Main state account
        @param founder:
        @param ref_keys: keys of important accounts which
            will be used by Leverage Staking for checking input
            accounts in various instructions.
        @param strategy_config: Used to communicate config params
        in Init and SetConfig instructions.
        :return:
        """
        txt_sol_mint = address.find_txt_sol_mint(la_state)

        acc_keys = {
            "leverage_staking_state": (la_state, True, False),
            "sol_wallet": (
                address.create_sol_wallet_addr(ref_keys.admin_authority),
                True,
                False,
            ),
            "st_sol_wallet": (
                address.find_st_sol_wallet(la_state),
                True,
                False,
            ),
            "txt_sol_wallet": (
                address.find_txt_sol_wallet(la_state),
                True,
                False,
            ),
            "obligation": (
                address.find_obligation(la_state),
                True,
                False,
            ),
            "funding_account": (founder, True, True),
            "txt_sol_mint": (txt_sol_mint, True, False),
            "solend_lending_market": (ref_keys.solend_lending_market, False, False),
            "solend_sol_reserve": (ref_keys.solend_sol_reserve, False, False),
            "solend_st_sol_reserve": (ref_keys.solend_st_sol_reserve, False, False),
            "st_sol_mint_account": (ref_keys.st_sol_mint, False, False),
            "admin_authority": (ref_keys.admin_authority, False, False),
            "txt_sol_mint_authority": (
                address.find_txt_sol_mint_authority(txt_sol_mint),
                False,
                False,
            ),
            "system_program": (SYS_PROGRAM_ID, False, False),
            "spl_token_program": (cfg.spl_token_program, False, False),
            "solend_program": (ref_keys.solend_id, False, False),
            "rent_sysvar": (cfg.rent_sysvar, False, False),
            "clock_sysvar": (cfg.clock_sysvar, False, False),
        }

        ref_keys_params = entities.ReferentialKeysParams(
            pyth_st_sol_price=ref_keys.pyth_st_sol_price,
            pyth_sol_price=ref_keys.pyth_sol_price,
            st_sol_swap_queue=ref_keys.st_sol_swap_queue,
            ldo_swap_queue=ref_keys.ldo_swap_queue,
            lido_id=ref_keys.lido_id,
            lido_state=ref_keys.lido_state,
        )

        self._append_instruction(
            instruction=self.INSTRUCTION_ENUM.enum.Init,
            acc_keys=acc_keys,
            data=dict(
                keys=ref_keys_params.as_dict(),
                strategy_config=strategy_config.as_dict(),
            ),
        )

        return self

    def set_config(
        self,
        strategy_config: entities.LeverageStakingConfigExternal,
        admin_authority: PublicKey,
        la_state: PublicKey = None,
    ):
        """
        Set config
        @param strategy_config: Used to communicate config params in Init and SetConfig
        instructions.
        @param admin_authority:
        @param la_state:
        :return:
        """

        self._append_instruction(
            instruction=self.INSTRUCTION_ENUM.enum.SetConfig,
            acc_keys={
                "leverage_staking_state": (la_state, True, False),
                "admin_authority": (admin_authority, False, True),
            },
            data=dict(strategy_config=strategy_config.as_dict()),
        )

        return self

    def deposit(
        self,
        amount: int,
        la_state: PublicKey,
        source_wallet: PublicKey,
        target_wallet: PublicKey,
    ):
        """
        Deposit SOL. Change investors SOL to txtSOL tokens.
        @param amount:
        @param la_state:
        @param source_wallet:
        @param target_wallet:
        :return:
        """

        txt_sol_mint = address.find_txt_sol_mint(la_state)
        operational_authority = address.find_operational_authority(la_state)
        sol_wallet = address.create_sol_wallet_addr(operational_authority)

        self._append_instruction(
            instruction=self.INSTRUCTION_ENUM.enum.Deposit,
            acc_keys={
                "leverage_staking_state": (la_state, True, False),
                "source_wallet": (source_wallet, True, True),
                "target_wallet": (target_wallet, True, False),
                "sol_wallet": (
                    sol_wallet,
                    True,
                    False,
                ),
                "txt_sol_mint": (txt_sol_mint, True, False),
                "txt_sol_mint_authority": (
                    address.find_txt_sol_mint_authority(txt_sol_mint),
                    False,
                    False,
                ),
                "spl_token_account": (spl_consts.TOKEN_PROGRAM_ID, False, False),
                "system_program": (SYS_PROGRAM_ID, False, False),
            },
            data=dict(amount=amount),
        )

        return self

    def increase_leverage(
        self, account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None
    ):
        """
        Increases strategy leverage (i.e. borrows more) if it is allowed by config
        and desirable from business logic perspective.
        :return:
        """
        pass

    def setup_withdraw(self, amount: float, **account_references):
        """
        Setup assets withdraw. Withdraw is not momentary process.
        @param amount:
        @param account_references:
        :return:
        """

    def claim_withdraw(
        self, account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None
    ):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        @param account_references:
        :return:
        """
        pass

    def update_exchange_rate(
        self, la_state: PublicKey, ref_keys: entities.ReferentialKeys
    ):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        @param la_state:
        @param ref_keys:
        :return:
        """

        operational_authority = address.find_operational_authority(la_state)
        sol_wallet = address.create_sol_wallet_addr(operational_authority)

        self._append_instruction(
            instruction=self.INSTRUCTION_ENUM.enum.UpdateExchangeRate,
            acc_keys={
                "leverage_staking_state": (la_state, True, False),
                "sol_wallet": (sol_wallet, False, False),
                "solend_obligation": (address.find_obligation(la_state), False, False),
                "solend_st_sol_reserve": (ref_keys.solend_st_sol_reserve, False, False),
                "solend_sol_reserve": (ref_keys.solend_sol_reserve, False, False),
                "pyth_st_sol_price": (ref_keys.pyth_st_sol_price, False, False),
                "pyth_sol_price": (ref_keys.pyth_sol_price, False, False),
                "st_sol_swap_queue": (ref_keys.st_sol_swap_queue, False, False),
                "ldo_swap_queue": (ref_keys.ldo_swap_queue, False, False),
            },
            data={},
        )

        return self
