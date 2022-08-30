from dataclasses import dataclass
from typing import List

from solana import sysvar
from solana.publickey import PublicKey
from solana.system_program import SYS_PROGRAM_ID
from solana.transaction import AccountMeta
from spl.token import constants as spl_constants

from src import address
from src.entities import (
    AccountKeysStructure,
    DataStructure,
    ReferentialKeys,
)


@dataclass
class ReferentialKeysParams(DataStructure):
    pyth_st_sol_price: PublicKey
    pyth_sol_price: PublicKey
    st_sol_swap_queue: PublicKey
    ldo_swap_queue: PublicKey
    lido_id: PublicKey
    lido_state: PublicKey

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
        operational_authority = address.find_operational_authority(ls_state, program_id)
        sol_wallet = address.create_sol_wallet_addr(operational_authority)

        st_sol_wallet = address.find_st_sol_wallet(ls_state, program_id)
        txt_sol_wallet = address.find_txt_sol_wallet(ls_state, program_id)
        obligation = address.find_obligation(ls_state, program_id)

        return [
            AccountMeta(ls_state, is_writable=True, is_signer=False),
            AccountMeta(sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(st_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_wallet, is_writable=True, is_signer=False),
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
    amount: int
    ls_state: PublicKey
    source_wallet: PublicKey
    target_wallet: PublicKey
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        txt_sol_mint = address.find_txt_sol_mint(self.ls_state, self.program_id)
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        sol_wallet = address.create_sol_wallet_addr(operational_authority)
        txt_sol_mint_authority = address.find_txt_sol_mint_authority(
            txt_sol_mint, self.program_id
        )

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=True),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_mint_authority, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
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
        txt_sol_wallet = address.find_txt_sol_wallet(self.ls_state, self.program_id)

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.admin_authority, is_writable=False, is_signer=True),
            AccountMeta(self.target_wallet, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
        ]


@dataclass
class ClaimWithdrawParams(AccountKeysStructure):
    ls_state: PublicKey
    source_wallet: PublicKey
    target_wallet: PublicKey
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        sol_wallet = address.create_sol_wallet_addr(operational_authority)
        txt_sol_wallet = address.find_txt_sol_wallet(self.ls_state, self.program_id)
        txt_sol_mint = address.find_txt_sol_mint(self.ls_state, self.program_id)

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_wallet, is_writable=True, is_signer=False),
            AccountMeta(txt_sol_mint, is_writable=True, is_signer=False),
            AccountMeta(operational_authority, is_writable=False, is_signer=False),
            AccountMeta(
                spl_constants.TOKEN_PROGRAM_ID, is_writable=False, is_signer=False
            ),
            AccountMeta(SYS_PROGRAM_ID, is_writable=False, is_signer=False),
        ]


@dataclass
class UpdateExchangeRateParams(AccountKeysStructure):
    ls_state: PublicKey
    ref_keys: ReferentialKeys
    program_id: PublicKey

    def as_account_keys(self) -> List[AccountMeta]:
        ref_keys = self.ref_keys
        operational_authority = address.find_operational_authority(
            self.ls_state, self.program_id
        )
        sol_wallet = address.create_sol_wallet_addr(operational_authority)
        obligation = address.find_obligation(self.ls_state, self.program_id)

        return [
            AccountMeta(self.ls_state, is_writable=True, is_signer=False),
            AccountMeta(sol_wallet, is_writable=False, is_signer=False),
            AccountMeta(obligation, is_writable=False, is_signer=False),
            AccountMeta(
                ref_keys.solend_st_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(
                ref_keys.solend_sol_reserve, is_writable=False, is_signer=False
            ),
            AccountMeta(ref_keys.pyth_st_sol_price, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.pyth_sol_price, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.st_sol_swap_queue, is_writable=False, is_signer=False),
            AccountMeta(ref_keys.ldo_swap_queue, is_writable=False, is_signer=False),
        ]
