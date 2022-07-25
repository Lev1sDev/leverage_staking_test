from typing import (
    Dict,
    Tuple,
)

from borsh_construct import CStruct
from solana.publickey import PublicKey
from solana.system_program import SYS_PROGRAM_ID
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
from borsh_construct import (
    U64,
)


class LeverageStakingExecutor(BaseExecutor):
    """
    Execute Leverage staking smart contract instructions
    """

    def _config_account_references(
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
            founder: PublicKey = None,
            account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None,
    ):
        """
        First stage to initialize program instance.
        @param leverage_staking_state: Main state account
        @param founder:
        @param ref_keys: keys of important accounts which
            will be used by Leverage Staking for checking input
            accounts in various instructions.
        @param strategy_config: Used to communicate config params
        in Init and SetConfig instructions.
        @param account_references:
        :return:
        """
        txt_sol_mint = address.find_txt_sol_mint(leverage_staking_state)

        keys = {
            "leverage_staking_state": (leverage_staking_state, True, False),
            "sol_wallet": (
                address.create_sol_wallet_addr(ref_keys.admin_authority),
                True,
                False,
            ),
            "st_sol_wallet": (
                address.find_st_sol_wallet(leverage_staking_state),
                True,
                False,
            ),
            "txt_sol_wallet": (
                address.find_txt_sol_wallet(leverage_staking_state),
                True,
                False,
            ),
            "obligation": (
                address.find_obligation(leverage_staking_state),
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

        struct = CStruct(
            "keys" / ref_keys.get_structure(),
            "strategy_config" / strategy_config.get_structure(),
        )

        built_struct = struct.build(
            {
                "keys": {k: str(v) for k, v in vars(ref_keys).items()},
                "strategy_config": {
                    "min_ltv": strategy_config.min_ltv,
                    "max_ltv": strategy_config.max_ltv,
                    "profit_percent": strategy_config.profit_percent,
                    "profit_calc_interval": strategy_config.profit_calc_interval,
                    "max_pool_value": strategy_config.max_pool_value,
                    "profit_wallet": str(strategy_config.profit_wallet),
                },
            }
        )

        self._instructions.append(
            TransactionInstruction(
                keys=self._config_account_references(keys, account_references),
                program_id=cfg.program_id,
                data=built_struct,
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

        struct = CStruct("strategy_config" / strategy_config.get_structure())
        data = struct.build({
            "strategy_config": {
                "min_ltv": strategy_config.min_ltv,
                "max_ltv": strategy_config.max_ltv,
                "profit_percent": strategy_config.profit_percent,
                "profit_calc_interval": strategy_config.profit_calc_interval,
                "max_pool_value": strategy_config.max_pool_value,
                "profit_wallet": str(strategy_config.profit_wallet),
            }
        })

        self._instructions.append(TransactionInstruction(
            keys=self._config_account_references(keys, account_references),
            program_id=cfg.program_id,
            data=data,
        ))

        return self

    def deposit(
            self, amount: int, la_state: PublicKey, admin_authority: PublicKey,
            account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None,
    ):
        """
        Deposit SOL. Change investors SOL to txtSOL tokens.
        @param amount:
        @param account_references:
        :return:
        """

        txt_sol_mint = address.find_txt_sol_mint(la_state)

        keys = {
            "leverage_staking_state": (la_state, True, False),
            "admin_authority": (admin_authority, True, True),
            "spl_token_account": (address.find_txt_sol_wallet(la_state), True, False),
            "sol_wallet": (address.create_sol_wallet_addr(admin_authority), True, False),
            "txt_sol_mint": (txt_sol_mint, True, False),
            "txt_sol_mint_authority": (address.find_txt_sol_mint_authority(txt_sol_mint), False, False),
            "spl_token_program": (cfg.spl_token_program, False, False),
            "system_program": (SYS_PROGRAM_ID, False, False)
        }

        self._instructions.append(TransactionInstruction(
            keys=self._config_account_references(keys, account_references),
            program_id=cfg.program_id,
            data=CStruct("amount" / U64).build({
                "amount": amount
            })
        ))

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
            self, account_references: Dict[str, Tuple[PublicKey, bool, bool]] = None
    ):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        @param account_references:
        :return:
        """
        pass
