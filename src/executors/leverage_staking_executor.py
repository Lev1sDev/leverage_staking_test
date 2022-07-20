from typing import (
    Dict,
    Tuple,
)

from borsh_construct import CStruct
from solana.publickey import PublicKey
from solana.transaction import (
    AccountMeta,
    TransactionInstruction,
)

from config import cfg
from src import (
    address,
    entities,
)
from src.executors.base import BaseExecutor


class LeverageStakingExecutor(BaseExecutor):
    """
    Execute Leverage staking smart contract instructions
    """

    def __config_account_references(
            self,
            acc_refs: Dict[str, Tuple[PublicKey, bool, bool]],
            extra_acc_refs: Dict[str, Tuple[PublicKey, bool, bool]],
    ):
        extra_acc_refs = extra_acc_refs or {}
        result_refs = []

        for key, vals in acc_refs.items():
            key_vals = extra_acc_refs.get(key) or vals
            result_refs.append(
                AccountMeta(key_vals[0], is_writable=key_vals[1], is_signer=key_vals[2])
            )

        return result_refs

    def init(
            self,
            ref_keys: entities.ReferentialKeys,
            strategy_config: entities.LeverageStakingConfigExternal,
            leverage_staking_state: PublicKey = None,
            funder: PublicKey = None,
            account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None,
    ):
        """
        Initialize program instance.
        @param leverage_staking_state: Main state account
        @param funder:
        @param ref_keys: keys of important accounts which
            will be used by Leverage Staking for checking input
            accounts in various instructions.
        @param strategy_config: Used to communicate config params
        in Init and SetConfig instructions.
        @param account_references:
        :return:
        """

        # TODO create leverage_staking_state and funder if not exist

        txt_sol_mint = address.find_txt_sol_mint(leverage_staking_state)

        keys = {
            "leverage_staking_state": (leverage_staking_state, True, False),
            "sol_wallet": (
                address.create_sol_wallet_addr(ref_keys.admin_authority),
                True,
                False,
            ),
            "st_sol_wallet": (address.find_st_sol_wallet(leverage_staking_state), True, False),
            "txt_sol_wallet": (address.find_txt_sol_wallet(leverage_staking_state), True, False),
            "obligation": (address.find_obligation(leverage_staking_state), True, False),
            "funding_account": (funder, True, True),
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
            "system_program": (cfg.system_program, False, False),
            "spl_token_program": (cfg.spl_token_program, False, False),
            "solend_program": (ref_keys.solend_id, False, False),
            "rent_sysvar": (cfg.rent_sysvar, False, False),
            "clock_sysvar": (cfg.clock_sysvar, False, False),
        }

        self.__instructions.append(
            TransactionInstruction(
                keys=self.__config_account_references(keys, account_references),
                program_id=cfg.program_id,
                data=CStruct(
                    "keys" / ref_keys.get_structure(),
                    "strategy_config" / strategy_config.get_structure(),
                ).build(
                    {"keys": vars(ref_keys), "strategy_config": vars(strategy_config)}
                ),
            )
        )

        return self

    def set_config(
            self,
            strategy_config: entities.LeverageStakingConfigExternal,
            admin_authority: PublicKey,
            leverage_staking_state: PublicKey = None,
            account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None,
    ):
        """
        Set config
        @param strategy_config: Used to communicate config params in Init and SetConfig
        instructions.
        @param admin_authority:
        @param account_references:
        @param leverage_staking_state:
        :return:
        """

        keys = {
            "leverage_staking_state": (leverage_staking_state, True, False),
            "admin_authority": (admin_authority, False, True),
        }
        self.__instructions.append(
            TransactionInstruction(
                keys=self.__config_account_references(keys, account_references),
                program_id=cfg.program_id,
                data=CStruct("strategy_config" / strategy_config.get_structure()).build(
                    {"strategy_config": vars(strategy_config)}
                ),
            )
        )

        return self

    def deposit(
            self,
            amount: float,
            account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None,
    ):
        """
        Deposit SOL. Change investors SOL to txtSOL tokens.
        @param amount:
        @param account_references:
        :return:
        """
        pass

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
            self, account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None
    ):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        @param account_references:
        :return:
        """
        pass
