from dataclasses import dataclass
from typing import List

from solana import system_program
from solana.publickey import PublicKey
from solana.transaction import AccountMeta
from spl.token import constants as spl_constants

from src.entities import AccountKeysStructure


@dataclass
class InitializePairParams(AccountKeysStructure):
    funder: PublicKey  # Funding account.
    authority: PublicKey  # Update authority.
    mint_a: PublicKey  # Token mint A.
    mint_b: PublicKey  # Token mint B.
    pair_state: PublicKey  # Token pair state. ***Uninitialized***.
    swap_queue_a: PublicKey  # Swap A to B request queue. ***Uninitialized***.
    swap_queue_b: PublicKey  # Swap B to A request queue. ***Uninitialized***.
    program_wallet_a: PublicKey  # Wallet A. ***Initialized or not***.
    program_wallet_b: PublicKey  # Wallet B. ***Initialized or not***.

    system_program: PublicKey = (
        system_program.SYS_PROGRAM_ID
    )  # [key: &solana_program::system_program::id()],
    spl_token: PublicKey = spl_constants.TOKEN_PROGRAM_ID  # [key: &spl_token::id()]

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.funder, is_writable=True, is_signer=True),
            AccountMeta(self.authority, is_writable=False, is_signer=True),
            AccountMeta(self.mint_a, is_writable=False, is_signer=False),
            AccountMeta(self.mint_b, is_writable=False, is_signer=False),
            AccountMeta(self.pair_state, is_writable=True, is_signer=False),
            AccountMeta(self.swap_queue_a, is_writable=True, is_signer=False),
            AccountMeta(self.swap_queue_b, is_writable=True, is_signer=False),
            AccountMeta(self.program_wallet_a, is_writable=True, is_signer=False),
            AccountMeta(self.program_wallet_b, is_writable=True, is_signer=False),
            AccountMeta(self.system_program, is_writable=False, is_signer=False),
            AccountMeta(self.spl_token, is_writable=False, is_signer=False),
        ]


@dataclass
class SetSwapConfigParams(AccountKeysStructure):
    pair_state: PublicKey  # Token pair state.
    authority: PublicKey  # Update authority.

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.pair_state, is_writable=True, is_signer=False),
            AccountMeta(self.authority, is_writable=False, is_signer=True),
        ]


@dataclass
class SetupSwapParams(AccountKeysStructure):
    pair_state: PublicKey  # Token pair state.
    swap_queue: PublicKey  # Swap Queue.
    program_wallet: PublicKey  # Wallet
    source_wallet: PublicKey  # Source wallet.
    target_wallet: PublicKey  # Target wallet.
    owner: PublicKey  # Owner of request.
    spl_token: PublicKey = (
        spl_constants.TOKEN_PROGRAM_ID
    )  # SPL Token program. For transfer tokens.

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.pair_state, is_writable=True, is_signer=False),
            AccountMeta(self.swap_queue, is_writable=True, is_signer=False),
            AccountMeta(self.program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.owner, is_writable=False, is_signer=True),
            AccountMeta(self.spl_token, is_writable=False, is_signer=False),
        ]


@dataclass
class CancelSwapParams(AccountKeysStructure):
    pair_state: PublicKey  # State
    swap_queue: PublicKey  # Swap Queue.
    source_program_wallet: PublicKey  # Source Program Wallet.
    target_program_wallet: PublicKey  # Target Program Wallet.
    source_wallet: PublicKey  # Source wallet.
    target_wallet: PublicKey  # Target wallet.
    owner: PublicKey  # Owner of request.
    spl_token: PublicKey = (
        spl_constants.TOKEN_PROGRAM_ID
    )  # SPL Token program. For transfer tokens.

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.pair_state, is_writable=False, is_signer=False),
            AccountMeta(self.swap_queue, is_writable=True, is_signer=False),
            AccountMeta(self.source_program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.source_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.owner, is_writable=False, is_signer=True),
            AccountMeta(self.spl_token, is_writable=False, is_signer=True),
        ]


@dataclass
class ClaimSwapParams(AccountKeysStructure):
    pair_state: PublicKey  # State
    swap_queue: PublicKey  # Swap Queue.
    program_wallet: PublicKey  # Wallet.
    target_wallet: PublicKey  # Target wallet.
    spl_token: PublicKey = (
        spl_constants.TOKEN_PROGRAM_ID
    )  # SPL Token program. For transfer tokens.

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.pair_state, is_writable=False, is_signer=False),
            AccountMeta(self.swap_queue, is_writable=True, is_signer=False),
            AccountMeta(self.program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.spl_token, is_writable=False, is_signer=False),
        ]


@dataclass
class MakeSwapProgressAccounts(AccountKeysStructure):
    pair_state: PublicKey  # State.
    swap_queue: PublicKey  # Swap Queue.
    source_program_wallet: PublicKey  # Source Wallet.
    target_program_wallet: PublicKey  # Target wallet.
    spl_token: PublicKey = (
        spl_constants.TOKEN_PROGRAM_ID
    )  # SPL Token program. For transfer tokens.

    def as_account_keys(self) -> List[AccountMeta]:
        return [
            AccountMeta(self.pair_state, is_writable=False, is_signer=False),
            AccountMeta(self.swap_queue, is_writable=True, is_signer=False),
            AccountMeta(self.source_program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.target_program_wallet, is_writable=True, is_signer=False),
            AccountMeta(self.spl_token, is_writable=False, is_signer=False),
        ]
