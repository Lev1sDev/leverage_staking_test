from borsh_construct import CStruct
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

    def init(
        self,
        ref_keys: entities.ReferentialKeys,
        strategy_config: entities.LeverageStakingConfigExternal,
    ):
        """
        Initialize program instance.
        @param ref_keys: keys of important accounts which
            will be used by Leverage Staking for checking input
            accounts in various instructions.
        @param strategy_config: Used to communicate config params
        in Init and SetConfig instructions.
        :return:
        """

        operational_authority = address.find_operational_authority()

        self.__instructions.append(
            TransactionInstruction(
                keys=[
                    AccountMeta(
                        cfg.leverage_staking_state, is_writable=True, is_signer=False
                    ),
                    AccountMeta(
                        address.create_sol_wallet_addr(operational_authority),
                        is_writable=True,
                        is_signer=False,
                    ),
                    AccountMeta(
                        address.find_st_sol_wallet(), is_writable=True, is_signer=False
                    ),
                    AccountMeta(
                        cfg.txt_sol_wallet, is_writable=True, is_signer=False
                    ),  # TODO PDA
                    AccountMeta(cfg.funding_account, is_writable=True, is_signer=True),
                    AccountMeta(
                        address.find_txt_sol_mint(), is_writable=True, is_signer=False
                    ),
                    AccountMeta(
                        cfg.st_sol_mint_account, is_writable=False, is_signer=False
                    ),
                    AccountMeta(
                        operational_authority, is_writable=False, is_signer=False
                    ),
                    AccountMeta(
                        address.find_txt_sol_mint_authority(),
                        is_writable=False,
                        is_signer=False,
                    ),
                    AccountMeta(cfg.system_program, is_writable=False, is_signer=False),
                    AccountMeta(
                        cfg.spl_token_program, is_writable=False, is_signer=False
                    ),
                ],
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

    def set_config(self, strategy_config: entities.LeverageStakingConfigExternal):
        """
        Set config
        @param strategy_config: Used to communicate config params in Init and SetConfig
        instructions.
        :return:
        """
        operational_authority = address.find_operational_authority()
        self.__instructions.append(
            TransactionInstruction(
                keys=[
                    AccountMeta(
                        cfg.leverage_staking_state, is_writable=True, is_signer=False
                    ),
                    AccountMeta(
                        operational_authority, is_writable=False, is_signer=True
                    ),
                ],
                program_id=cfg.program_id,
                data=CStruct("strategy_config" / strategy_config.get_structure()).build(
                    {"strategy_config": vars(strategy_config)}
                ),
            )
        )

    def deposit(self, amount: float):
        """
        Deposit SOL. Change investors SOL to txtSOL tokens.
        @param amount:
        :return:
        """
        pass

    def increase_leverage(self):
        """
        Increases strategy leverage (i.e. borrows more) if it is allowed by config
        and desirable from business logic perspective.
        :return:
        """
        pass

    def setup_withdraw(self, amount: float):
        """
        Setup assets withdraw. Withdraw is not momentary process.
        @param amount:
        :return:
        """

    def claim_withdraw(self):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        :return:
        """
        pass

    def update_exchange_rate(self):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        :return:
        """
        pass
