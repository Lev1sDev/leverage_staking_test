from typing import (
    Dict,
    Tuple,
)

from solana.publickey import PublicKey

from config import cfg
from src.entities import (
    DexConfig,
    LeverageStakingConfigExternal,
    ReferentialKeys,
)
from src.executor import BaseExecutor
from src.leverage_staking import entities
from src.leverage_staking.entities import (
    CancelSwapParams,
    ClaimWithdrawParams,
    ComputeBudgetParams,
    DepositParams,
    DepositToLidoParams,
    InitContractParams,
    InitInvestParams,
    RebalanceParams,
    ReferentialKeysParams,
    SetConfigParams,
    SetupWithdrawParams,
    SwapAndPayParams,
    UpdateExchangeRateParams,
    SetRewardsTsParams,
)
from src.leverage_staking.layout import CONTRACT_LAYOUT


class LeverageStakingExecutor(BaseExecutor):
    """
    Execute Leverage staking smart contract instructions
    """

    CONTRACT_LAYOUT = CONTRACT_LAYOUT
    MAIN_PROGRAM_ID = cfg.ls_program.public_key

    def init(
        self,
        ref_keys: ReferentialKeys,
        strategy_config: LeverageStakingConfigExternal,
        ls_state: PublicKey,
        funder_account: PublicKey,
    ):
        """
        First stage to initialize program instance.
        @param ls_state: Main state account
        @param funder_account:
        @param ref_keys: keys of important accounts which
            will be used by Leverage Staking for checking input
            accounts in various instructions.
        @param strategy_config: Used to communicate config params
        in Init and SetConfig instructions.
        :return:
        """
        self._append_instruction(
            instruction_name="Init",
            acc_keys=InitContractParams(
                ls_state=ls_state,
                program_id=self.MAIN_PROGRAM_ID,
                ref_keys=ref_keys,
                funding_account=funder_account,
            ),
            data=dict(
                keys=ReferentialKeysParams(
                    pyth_st_sol_price=ref_keys.pyth_st_sol_price,
                    pyth_sol_price=ref_keys.pyth_sol_price,
                    dex_connector_id=ref_keys.dex_connector_id,
                    ltv_admin=funder_account,
                    lido_id=ref_keys.lido_id,
                    lido_state=ref_keys.lido_state,
                    gas_wallet=ref_keys.gas_wallet,
                    profit_wallet=ref_keys.profit_wallet,
                ).as_dict(),
                strategy_config=strategy_config.as_dict(),
            ),
        )

        return self

    def set_config(
        self,
        strategy_config: LeverageStakingConfigExternal,
        ls_state: PublicKey,
        admin_authority: PublicKey,
    ):
        """
        Set config
        @param strategy_config: Used to communicate config params in Init and SetConfig
        instructions.
        @param admin_authority:
        @param ls_state:
        :return:
        """

        self._append_instruction(
            instruction_name="SetConfig",
            acc_keys=SetConfigParams(
                ls_state=ls_state, admin_authority=admin_authority
            ),
            data=dict(strategy_config=strategy_config.as_dict()),
        )

        return self

    def deposit(
        self,
        ref_keys: ReferentialKeys,
        amount: int,
        ls_state: PublicKey,
        source_wallet: PublicKey,
        target_wallet: PublicKey,
        user_transfer_authority: PublicKey,
    ):
        """
        Deposit SOL. Change investors SOL to txtSOL tokens.
        @param ref_keys:
        @param amount:
        @param ls_state:
        @param source_wallet:
        @param target_wallet:
        @param user_transfer_authority:
        :return:
        """
        self._append_instruction(
            instruction_name="Deposit",
            acc_keys=DepositParams(
                ref_keys=ref_keys,
                amount=amount,
                ls_state=ls_state,
                user_transfer_authority=user_transfer_authority,
                program_id=self.MAIN_PROGRAM_ID,
                source_wallet=source_wallet,
                target_wallet=target_wallet,
            ),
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

    def setup_withdraw(
        self,
        amount: int,
        ls_state: PublicKey,
        source_wallet: PublicKey,
        target_wallet: PublicKey,
        admin_authority: PublicKey,
    ):
        """
        Setup assets withdraw. Withdraw is not momentary process.
        @param amount:
        @param ls_state:
        @param source_wallet:
        @param target_wallet:
        @param admin_authority:
        :return:
        """
        self._append_instruction(
            instruction_name="SetupWithdraw",
            acc_keys=SetupWithdrawParams(
                amount=amount,
                ls_state=ls_state,
                program_id=self.MAIN_PROGRAM_ID,
                source_wallet=source_wallet,
                target_wallet=target_wallet,
                admin_authority=admin_authority,
            ),
            data=dict(amount=amount),
        )

        return self

    def claim_withdraw(
        self,
        ref_keys: ReferentialKeys,
        ls_state: PublicKey,
        source_wallet: PublicKey,
        target_wallet: PublicKey,
        c_sol_mint: PublicKey,
        solend_sol_supply: PublicKey,
        switchboard_sol_price: PublicKey,
    ):
        """
        Claim SOL transfer(s) for all existing withdrawal requests.
        @param ref_keys:
        @param ls_state:
        @param source_wallet:
        @param target_wallet:
        @param c_sol_mint:
        @param solend_sol_supply:
        @param switchboard_sol_price:
        :return:
        """
        self._append_instruction(
            instruction_name="ClaimWithdraw",
            acc_keys=ClaimWithdrawParams(
                ref_keys=ref_keys,
                ls_state=ls_state,
                program_id=self.MAIN_PROGRAM_ID,
                source_wallet=source_wallet,
                target_wallet=target_wallet,
                c_sol_mint=c_sol_mint,
                solend_sol_supply=solend_sol_supply,
                switchboard_sol_price=switchboard_sol_price,
            ),
            data={},
        )

        return self

    def update_exchange_rate(
        self,
        ls_state: PublicKey,
        ref_keys: entities.ReferentialKeys,
        admin_authority: PublicKey,
    ):
        """
        Updates SOL <-> txtSOL exchange rate.
        @param ls_state:
        @param ref_keys:
        @param admin_authority:
        :return:
        """

        self._append_instruction(
            instruction_name="UpdateExchangeRate",
            acc_keys=UpdateExchangeRateParams(
                ls_state=ls_state,
                ref_keys=ref_keys,
                program_id=self.MAIN_PROGRAM_ID,
                admin_authority=admin_authority,
            ),
            data={},
        )

        return self

    def rebalance(
        self,
        ls_state: PublicKey,
        ref_keys: ReferentialKeys,
        admin_authority: PublicKey,
        solend_sol_supply: PublicKey,
        solend_st_sol_supply: PublicKey,
        solend_cst_sol_supply: PublicKey,
        solend_fee_receiver: PublicKey,
        switchboard_sol_price: PublicKey,
        switchboard_st_sol_price: PublicKey,
        trace_id: int,
    ):
        """
        Maintains configured LTV and also do other important internal processes.
        @param ls_state:
        @param ref_keys:
        @param admin_authority:
        @param solend_sol_supply:
        @param solend_st_sol_supply:
        @param solend_cst_sol_supply:
        @param solend_fee_receiver:
        @param switchboard_sol_price:
        @param switchboard_st_sol_price:
        @param bump_seed:
        @param trace_id:
        :return:
        """

        self._append_instruction(
            instruction_name="Rebalance",
            acc_keys=RebalanceParams(
                ls_state=ls_state,
                ref_keys=ref_keys,
                program_id=self.MAIN_PROGRAM_ID,
                admin_authority=admin_authority,
                solend_sol_supply=solend_sol_supply,
                solend_st_sol_supply=solend_st_sol_supply,
                solend_cst_sol_supply=solend_cst_sol_supply,
                solend_fee_receiver=solend_fee_receiver,
                switchboard_sol_price=switchboard_sol_price,
                switchboard_st_sol_price=switchboard_st_sol_price,
            ),
            data=dict(trace_id=trace_id),
        )

        return self

    def swap_and_pay(
        self,
        ls_state: PublicKey,
        ref_keys: ReferentialKeys,
        initialized_token_pair: PublicKey,
        dex_con_setup_owner: PublicKey,
        dex_config: DexConfig,
    ):
        """
        Swaps stSOLs through DEX connector. Pays to Texture and the Bot.
        @param ls_state:
        @param ref_keys:
        @param initialized_token_pair:
        @param dex_con_setup_owner:
        @param dex_config:
        :return:
        """

        self._append_instruction(
            instruction_name="SwapAndPay",
            acc_keys=SwapAndPayParams(
                ls_state=ls_state,
                ref_keys=ref_keys,
                program_id=self.MAIN_PROGRAM_ID,
                initialized_token_pair=initialized_token_pair,
                dex_con_setup_owner=dex_con_setup_owner,
                dex_config=dex_config,
            ),
            data={},
        )

        return self

    def deposit_to_lido(
        self,
        ls_state: PublicKey,
        ref_keys: ReferentialKeys,
    ):
        """
        Deposits SOL from contract managed wallet to Lido.
        @param ls_state:
        @param ref_keys:
        :return:
        """
        self._append_instruction(
            instruction_name="DepositToLido",
            acc_keys=DepositToLidoParams(
                ls_state=ls_state, ref_keys=ref_keys, program_id=self.MAIN_PROGRAM_ID
            ),
            data={},
        )

        return self

    def compute_budget(
        self,
        ls_state: PublicKey,
    ):
        """
        Send it in one transaction with Rebalance to increase compute budget.
        @param ls_state:
        :return:
        """
        self._append_instruction(
            instruction_name="ComputeBudget",
            acc_keys=ComputeBudgetParams(ls_state=ls_state),
            data={},
        )

        return self

    def cancel_swap(
        self,
        ls_state: PublicKey,
        ref_keys: ReferentialKeys,
        initialized_token_pair: PublicKey,
        dex_con_setup_owner: PublicKey,
        dex_config: DexConfig,
        authority: PublicKey,
    ):
        """
        Cancels current stSOL->SOL swap operation.
        @param ls_state:
        @param ref_keys:
        @param initialized_token_pair:
        @param dex_con_setup_owner:
        @param dex_config:
        @param authority
        :return:
        """

        self._append_instruction(
            instruction_name="CancelSwap",
            acc_keys=CancelSwapParams(
                ls_state=ls_state,
                ref_keys=ref_keys,
                program_id=self.MAIN_PROGRAM_ID,
                initialized_token_pair=initialized_token_pair,
                dex_con_setup_owner=dex_con_setup_owner,
                dex_config=dex_config,
                authority=authority,
            ),
            data={},
        )

        return self

    def init_invest(
        self,
        ls_state: PublicKey,
        ref_keys: ReferentialKeys,
        c_sol_mint: PublicKey,
        admin_authority: PublicKey,
    ):
        """
        Initializes state data fields used then by Invest instruction.
        @param ls_state:
        @param ref_keys:
        @param c_sol_mint:
        @param admin_authority:
        :return:
        """
        self._append_instruction(
            instruction_name="InitInvest",
            acc_keys=InitInvestParams(
                ls_state=ls_state,
                program_id=self.MAIN_PROGRAM_ID,
                ref_keys=ref_keys,
                c_sol_mint=c_sol_mint,
                admin_authority=admin_authority,
            ),
            data={},
        )

        return self

    def set_rewards_ts(
        self,
        ls_state: PublicKey,
        admin_authority: PublicKey,
        timestamp: int,
    ):
        """
        Set rewards timestamp
        @param ls_state:
        @param admin_authority:
        @param timestamp:
        :return:
        """
        self._append_instruction(
            instruction_name="SetRewardsTs",
            acc_keys=SetRewardsTsParams(
                ls_state=ls_state,
                admin_authority=admin_authority,
            ),
            data=dict(timestamp=timestamp),
        )

        return self
