import copy
import logging

from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.api import Client
from spl.token import constants as spl_constants
from spl.token.client import Token
from spl.token.instructions import get_associated_token_address

from config import cfg
from src.dex_connector import address
from src.dex_connector.layout import SWAP_QUEUE_LAYOUT
from src.entities import DexConfig
from src.helpers import Account
from tests.dex_connector.claim_swap.conftest import call as claim_swap_call
from tests.dex_connector.init_pair.conftest import call as init_pair_state_call
from tests.dex_connector.make_swap_progress.conftest import make_full_swap
from tests.dex_connector.setup_swap.confitest import call as setup_swap_call

logger = logging.getLogger(__name__)


def test_e2e_logic(
    main_dex_config: DexConfig,
    main_test_wallet: Keypair,
    swap_amount: float,
    price_impact: int,
    single_swap_vol: int,
    slots_to_relax: int,
    spl_mint_from: PublicKey,
    spl_mint_to: PublicKey,
):
    """
    (Positive) Test full dex connector logic
    Given
        - Amount for swap
        - Price impact value for swap
        - Single swap volume (for dex settings)
        - Pair mints for swap (from dex-configs.yml)
        - Slot to relax value (from dex-configs.yml)
        - Mint from (Spl token mint)
        - MInt to (Spl token mint)
    Scenario steps:
        - Mint some tokens for mint wallets (if need)
        - Initialize token pair state (Send InitializePair instruction with correct params)
        - Start setup swap for current amount (Send SetupSwap instruction with correct params)
        - Check swap request in swap queue (Get account info for swap queue account)
        - Process swap and check correct swap value
         (Send MakeSwapProgress instruction in loop until swap will be completed)
        - Claim swap after process swap was complete (Send ClaimSwap instruction with correct params)
        - Check target wallet balance
    """

    amount_as_lamports = int(swap_amount * 10**9)
    price_import_for_swap = int(price_impact * 10**18)

    dex_authority = Keypair.generate()
    logger.info(f"Use Authority for Token pair: {dex_authority}")

    dex_config = copy.deepcopy(main_dex_config)
    dex_config.dex_settings[0].single_swap_vol = single_swap_vol
    dex_config.dex_settings[0].slots_to_relax = slots_to_relax

    # rotate mints in config
    dex_config.primary_mint = spl_mint_from
    dex_config.secondary_mint = spl_mint_to

    source_mint = dex_config.primary_mint
    target_mint = dex_config.secondary_mint
    mint_owner = dex_config.mint_owner

    client = Client(cfg.validator)

    logger.info(f"Use Dex config:\n{dex_config.as_log_info()}")

    source_wallet = get_associated_token_address(mint_owner.public_key, source_mint)
    target_wallet = get_associated_token_address(mint_owner.public_key, target_mint)

    start_balance = client.get_token_account_balance(source_wallet)
    start_balance = start_balance["result"]["value"]["uiAmount"]

    if start_balance <= swap_amount:
        logger.info(f"---- Mint some tokens for source mint: {source_mint} ----")
        # mint token for source wallet
        Token(
            program_id=spl_constants.TOKEN_PROGRAM_ID,
            pubkey=source_mint,
            payer=main_test_wallet,
            conn=client,
        ).mint_to(dest=source_wallet, amount=1000, mint_authority=mint_owner)
        start_balance = client.get_token_account_balance(source_wallet)["result"][
            "value"
        ]["uiAmount"]

    logger.info(f"---- Balance for source mint: {start_balance} ----")

    logger.info("---- Initialize token pair state ----")

    init_pair_state_call(
        main_test_wallet=main_test_wallet,
        config=dex_config,
        authority=dex_authority,
        market=dex_authority.public_key,
    )

    logger.info(f"Amount to swap: {swap_amount}\nPrice impact: {price_impact}")

    logger.info("---- Start setup swap ----")

    setup_swap_call(
        config=dex_config,
        amount=amount_as_lamports,
        authority=dex_authority,
        payer=main_test_wallet,
        price_impact=price_import_for_swap,
    )
    step_balance = client.get_token_account_balance(source_wallet)["result"]["value"][
        "uiAmount"
    ]
    actual_value = abs(start_balance - step_balance - swap_amount)
    assert (
        actual_value < 10**-9
    ), f"Failed source wallet balance: actual value: {actual_value}"

    logger.info("---- Get swap queue for current swap ----")

    swap_queue_data = Account(
        public_key=address.get_swap_queue(
            program_id=cfg.dex_program.public_key,
            source_mint=source_mint,
            target_mint=target_mint,
            market=dex_authority.public_key,
        )
    ).get_info(SWAP_QUEUE_LAYOUT)

    amount_to_swap = swap_queue_data.data[0].amount_to_swap
    remaining_amount = swap_queue_data.data[0].remaining_amount
    swapped_amount = swap_queue_data.data[0].swapped_amount

    assert (
        amount_to_swap == amount_as_lamports
    ), f"Incorrect amount_to_swap: {amount_to_swap}"
    logger.info(f"amount_to_swap: {amount_to_swap} correct")

    assert (
        remaining_amount == amount_as_lamports
    ), f"Incorrect remaining_amount: {remaining_amount}"
    logger.info(f"remaining_amount: {amount_to_swap} correct")

    assert swapped_amount == 0, f"Incorrect swapped_amount: {remaining_amount}"
    logger.info(f"swapped_amount {swapped_amount} is correct")

    for i, step_queue in enumerate(
        make_full_swap(
            dex_config=dex_config,
            authority=dex_authority.public_key,
            payer=main_test_wallet,
            return_step_result=True,
        ),
        start=1,
    ):
        logger.info(f"Check processed swap result for step {i + 1}")
        assert (
            step_queue.data[0].amount_to_swap == amount_as_lamports
        ), f"Incorrect swap amount"
        logger.info(
            f"Swap amount correct. Current value: {step_queue.data[0].amount_to_swap}"
        )
        assert (
            amount_as_lamports - single_swap_vol == step_queue.data[0].remaining_amount
        ), f"Single swap value correct: Remaining amount value: {step_queue.data[0].remaining_amount}"
        logger.info("Remaining amount correct")

    logger.info("Check swap queue after full swap..")

    swap_queue_data = Account(
        public_key=address.get_swap_queue(
            program_id=cfg.dex_program.public_key,
            source_mint=source_mint,
            target_mint=target_mint,
            market=dex_authority.public_key,
        )
    ).get_info(SWAP_QUEUE_LAYOUT)

    assert (
        swap_queue_data.data[0].amount_to_swap == amount_to_swap
    ), "Incorrect amount_to_swap in queue"
    logger.info(f"amount_to_swap: {amount_to_swap} correct")
    assert (
        swap_queue_data.data[0].remaining_amount == 0
    ), "Incorrect remaining_amount in queue"
    logger.info(f"remaining_amount: {amount_to_swap} correct")
    assert single_swap_vol * 2 - swap_queue_data.data[0].swapped_amount < 10**5
    logger.info(f"single_swap_vol: {swapped_amount} correct")

    balance_before = client.get_token_account_balance(target_wallet)["result"]["value"][
        "uiAmount"
    ]
    logger.info(f"Target wallet balance before claim swap: {balance_before}")

    claim_swap_call(
        config=dex_config,
        authority=dex_authority,
        with_setup_swap=False,
        payer=main_test_wallet,
    )

    balance_after = client.get_token_account_balance(target_wallet)["result"]["value"][
        "uiAmount"
    ]
    logger.info(f"target balance after claim swap: {balance_after}")

    assert abs(balance_before - balance_after - swapped_amount * 10**-9) < 10**-8
    logger.info("target wallet balance correct")

    logger.info(balance_before - balance_after - swapped_amount * 10**-9)
