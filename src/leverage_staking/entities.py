from dataclasses import dataclass
from typing import List

from solana import sysvar
from solana.publickey import PublicKey
from solana.system_program import SYS_PROGRAM_ID
from solana.transaction import AccountMeta
from spl.token import constants as spl_constants

from src.entities import (
    AccountKeysStructure,
    DataStructure,
    DexConfig,
    ReferentialKeys,
)
from src.leverage_staking import address


@dataclass
class ReferentialKeysParams(DataStructure):
    pyth_st_sol_price: PublicKey
    pyth_sol_price: PublicKey
    dex_connector_id: PublicKey
    ltv_admin: PublicKey
    lido_id: PublicKey
    lido_state: PublicKey
    gas_wallet: PublicKey
    profit_wallet: PublicKey

    def as_dict(self):
        return {k: bytes(v) for k, v in vars(self).items()}


@dataclass
class InitContractParams(AccountKeysStructure):
    ls_state: PublicKey
    funding_account: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        program_id = self.program_id
        ls_state = self.ls_state

        txt_sol_mint = address.find_txt_sol_mint(ls_state, program_id)
        txt_sol_mint_authority = address.find_txt_sol_mint_authority(
            txt_sol_mint, program_id
        )
        st_sol_wallet = address.find_st_sol_wallet(ls_state, program_id)
        cst_sol_wallet = address.find_cst_sol_wallet(ls_state, program_id)
        operational_authority = address.find_operational_authority(ls_state, program_id)
        obligation = address.find_obligation(ls_state, program_id)
        native_sol_wallet = address.find_native_sol_wallet(ls_state, program_id)
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(ls_state, program_id)

        return [
            AccountMeta(ls_state, is_writable=True, is_signer=False),
            AccountMeta(native_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(cst_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(obligation, is_writable=True, is_signer=False),
            AccountMeta(self.funding_account, is_writable=True, is_signer=True),
            AccountMeta(txt_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(
                ref_keys.solend_lending_market, is_writable=False, is_signer=False
            ),
            AccountMeta(
                ref_keys.solend_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(
                ref_keys.solend_st_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(
                spl_constants.WRAPPED_SOL_MINT, is_writable=False, is_signer=False
            ),
            AccountMeta(ref_keys.cst_sol_mint, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.st_sol_mint, is_writable=False, is_signer=False),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(txt_sol_mint_authority, is_writable=False, is_signer=False),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(ref_keys.solend_id, is_writable=False, is_signer=False),
            AccountMeta(sysvar.SYSVAR_RENT_PUBKEY, is_writable=False, is_signer=False),
            AccountMeta(sysvar.SYSVAR_CLOCK_PUBKEY, is_writable=False, is_signer=False),
        ]


@dataclass
class SetConfigParams(AccountKeysStructure):
    ls_state: PublicKey
    admin_authority: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.admin_authority, is_writable=False, is_signer=True),
        ]


@dataclass
class DepositParams(AccountKeysStructure):
    ref_keys: ReferentialKeys
    amount: int
    ls_state: PublicKey
    user_transfer_authority: PublicKey
    source_wallet: PublicKey
    target_wallet: PublicKey
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        txt_sol_mint = address.find_txt_sol_mint(self.ls_state, self.program_id)
        txt_sol_mint_authority = address.find_txt_sol_mint_authority(
            txt_sol_mint, self.program_id
        )
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(self.ref_keys.profit_wallet, is_writable=True, is_signer=False),
            AccountMeta(
                self.user_transfer_authority, is_writable=False, is_signer=True
            ),
            AccountMeta(txt_sol_mint_authority, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
        ]


@dataclass
class SetupWithdrawParams(AccountKeysStructure):
    amount: int
    ls_state: PublicKey
    source_wallet: PublicKey
    target_wallet: PublicKey
    program_id: PublicKey
    admin_authority: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        txt_sol_mint = address.find_txt_sol_mint(self.ls_state, self.program_id)

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(self.admin_authority, is_writable=False, is_signer=True),
            AccountMeta(self.target_wallet, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
        ]


@dataclass
class ClaimWithdrawParams(AccountKeysStructure):
    ref_keys: ReferentialKeys
    ls_state: PublicKey
    source_wallet: PublicKey
    target_wallet: PublicKey
    program_id: PublicKey
    c_sol_mint: PublicKey
    solend_sol_supply: PublicKey
    switchboard_sol_price: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        c_sol_wallet = address.find_c_sol_wallet(self.ls_state, self.program_id)
        lending_market_authority = address.find_lending_authority(
            ref_keys.solend_lending_market, ref_keys.solend_id
        )

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.solend_sol_reserve, is_writable=True, is_signer=False),
            AccountMeta(self.solend_sol_supply, is_writable=True, is_signer=False),
            AccountMeta(self.c_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(c_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(
                ref_keys.solend_lending_market, is_writable=False, is_signer=False
            ),
            AccountMeta(lending_market_authority, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.pyth_sol_price, is_writable=False, is_signer=False),
            AccountMeta(self.switchboard_sol_price, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.solend_id, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(sysvar.SYSVAR_CLOCK_PUBKEY, is_writable=False, is_signer=False),
        ]


@dataclass
class UpdateExchangeRateParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey
    admin_authority: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        native_sol_wallet = address.find_native_sol_wallet(
            self.ls_state, self.program_id
        )
        st_sol_wallet = address.find_st_sol_wallet(self.ls_state, self.program_id)
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        obligation = address.find_obligation(self.ls_state, self.program_id)
        st_sol_swap_queue = address.find_st_sol_to_sol_swap_queue(
            self.admin_authority, ref_keys.dex_connector_id, ref_keys.st_sol_mint
        )

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(native_sol_wallet, is_writable=False, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=False, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=False, is_signer=False),
            AccountMeta(obligation, is_writable=False, is_signer=False),
            AccountMeta(
                ref_keys.solend_st_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(
                ref_keys.solend_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(ref_keys.pyth_st_sol_price, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.pyth_sol_price, is_writable=False, is_signer=False),
            AccountMeta(st_sol_swap_queue, is_writable=False, is_signer=False),
        ]


@dataclass
class RebalanceParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey
    admin_authority: PublicKey
    solend_sol_supply: PublicKey
    solend_st_sol_supply: PublicKey
    solend_cst_sol_supply: PublicKey
    solend_fee_receiver: PublicKey
    switchboard_sol_price: PublicKey
    switchboard_st_sol_price: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        st_sol_wallet = address.find_st_sol_wallet(self.ls_state, self.program_id)
        cst_sol_wallet = address.find_cst_sol_wallet(self.ls_state, self.program_id)
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        obligation = address.find_obligation(self.ls_state, self.program_id)
        lending_market_authority = address.find_lending_authority(
            ref_keys.solend_lending_market, ref_keys.solend_id
        )

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(cst_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(obligation, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.solend_sol_reserve, is_writable=True, is_signer=False),
            AccountMeta(self.solend_sol_supply, is_writable=True, is_signer=False),
            AccountMeta(
                ref_keys.solend_st_sol_reserve, is_writable=True, is_signer=False
            ),
            AccountMeta(self.solend_st_sol_supply, is_writable=True, is_signer=False),
            AccountMeta(self.solend_cst_sol_supply, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.cst_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(self.solend_fee_receiver, is_writable=True, is_signer=False),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(
                ref_keys.solend_lending_market, is_writable=False, is_signer=False
            ),
            AccountMeta(lending_market_authority, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.pyth_sol_price, is_writable=False, is_signer=False),
            AccountMeta(self.switchboard_sol_price, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.pyth_st_sol_price, is_writable=False, is_signer=False),
            AccountMeta(
                self.switchboard_st_sol_price, is_writable=False, is_signer=False
            ),
            AccountMeta(ref_keys.solend_id, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(sysvar.SYSVAR_CLOCK_PUBKEY, is_writable=False, is_signer=False),
        ]


@dataclass
class DepositToLidoParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        st_sol_wallet = address.find_st_sol_wallet(self.ls_state, self.program_id)
        st_sol_mint_authority = address.find_st_sol_mint_authority(
            ref_keys.lido_state, ref_keys.lido_id
        )
        lido_reserve = address.find_lido_reserve(ref_keys.lido_state, ref_keys.lido_id)
        native_sol_wallet = address.find_native_sol_wallet(
            self.ls_state, self.program_id
        )
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        unwrap_aol_wallet = address.find_unwrap_sol_wallet(
            self.ls_state, self.program_id
        )
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(native_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(unwrap_aol_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.lido_state, is_writable=True, is_signer=False),
            AccountMeta(lido_reserve, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.st_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(
                spl_constants.WRAPPED_SOL_MINT, is_writable=False, is_signer=False
            ),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(st_sol_mint_authority, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.lido_id, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
        ]


@dataclass
class SwapAndPayParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey
    initialized_token_pair: PublicKey
    dex_con_setup_owner: PublicKey
    dex_config: DexConfig

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        st_sol_swap_queue = address.find_st_sol_to_sol_swap_queue(
            self.dex_con_setup_owner, ref_keys.dex_connector_id, ref_keys.st_sol_mint
        )
        dex_con_wallet = address.find_dex_connector_wallet(
            self.dex_con_setup_owner,
            ref_keys.dex_connector_id,
            self.dex_config.secondary_mint,
            self.dex_config.primary_mint,
        )
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        st_sol_wallet = address.find_st_sol_wallet(self.ls_state, self.program_id)
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        unwrap_sol_wallet = address.find_unwrap_sol_wallet(
            self.ls_state, self.program_id
        )
        native_sol_wallet = address.find_native_sol_wallet(
            self.ls_state, self.program_id
        )
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(native_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.profit_wallet, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.gas_wallet, is_writable=True, is_signer=False),
            AccountMeta(unwrap_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.initialized_token_pair, is_writable=True, is_signer=False),
            AccountMeta(st_sol_swap_queue, is_writable=True, is_signer=False),
            AccountMeta(dex_con_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(
                spl_constants.WRAPPED_SOL_MINT, is_writable=False, is_signer=False
            ),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.dex_connector_id, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
        ]


@dataclass
class CancelSwapParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey
    initialized_token_pair: PublicKey
    dex_con_setup_owner: PublicKey
    dex_config: DexConfig
    authority: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        st_sol_swap_queue = address.find_st_sol_to_sol_swap_queue(
            self.dex_con_setup_owner, ref_keys.dex_connector_id, ref_keys.st_sol_mint
        )
        st_sol_dex_con_wallet = address.find_dex_connector_wallet(
            self.dex_con_setup_owner,
            ref_keys.dex_connector_id,
            self.dex_config.secondary_mint,
            self.dex_config.primary_mint,
        )
        sol_dex_con_wallet = address.find_dex_connector_wallet(
            self.dex_con_setup_owner,
            ref_keys.dex_connector_id,
            self.dex_config.primary_mint,
            self.dex_config.secondary_mint,
        )
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        st_sol_wallet = address.find_st_sol_wallet(self.ls_state, self.program_id)
        spl_token_sol_wallet = address.find_spl_token_sol_wallet(
            self.ls_state, self.program_id
        )
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(spl_token_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(ref_keys.profit_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.initialized_token_pair, is_writable=True, is_signer=False),
            AccountMeta(st_sol_swap_queue, is_writable=True, is_signer=False),
            AccountMeta(st_sol_dex_con_wallet, is_writable=True, is_signer=False),
            AccountMeta(sol_dex_con_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.authority, is_writable=False, is_signer=True),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.dex_connector_id, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
        ]


@dataclass
class ComputeBudgetParams(AccountKeysStructure):
    ls_state: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
        ]


@dataclass
class InitInvestParams(AccountKeysStructure):
    ls_state: PublicKey
    program_id: PublicKey
    c_sol_mint: PublicKey
    admin_authority: PublicKey
    ref_keys: ReferentialKeys

    def as_account_keys(self) -> List[AccountMeta]:
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        c_sol_wallet = address.find_c_sol_wallet(self.ls_state, self.program_id)

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(c_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(
                self.ref_keys.solend_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(self.c_sol_mint, is_writable=False, is_signer=False),
            AccountMeta(self.admin_authority, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
            AccountMeta(sysvar.SYSVAR_RENT_PUBKEY, is_writable=False, is_signer=False),
        ]


@dataclass
class SetRewardsTsParams(AccountKeysStructure):
    ls_state: PublicKey
    admin_authority: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.admin_authority, is_writable=False, is_signer=True),
        ]
