from src.account_schema_fields import (
    IntField,
    PubkeyField,
    TabulationField,
)

LS_STATE_ACCOUNT_SCHEMA = {
    "state_fmt_version": IntField(bytes_length=1),
    "program_version": IntField(bytes_length=8),
    "magic": IntField(bytes_length=2),
    # bumb seed
    "txt_sol_mint": IntField(bytes_length=1),
    "txt_sol_mint_authority": IntField(bytes_length=1),
    "operational_authority": IntField(bytes_length=1),
    "txt_sol_wallet": IntField(bytes_length=1),
    "st_sol_wallet": IntField(bytes_length=1),
    "obligation": IntField(bytes_length=1),
    "_padding": TabulationField(bytes_length=7),
    "withdraw_queue_length": TabulationField(bytes_length=8),
    # ref keys
    "solend_id": PubkeyField(),
    "solend_lending_market": PubkeyField(),
    "solend_sol_reserve": PubkeyField(),
    "solend_st_sol_reserve": PubkeyField(),
    "pyth_st_sol_price": PubkeyField(),
    "pyth_sol_price": PubkeyField(),
    "st_sol_swap_queue": PubkeyField(),
    "ldo_swap_queue": PubkeyField(),
    "lido_id": PubkeyField(),
    "lido_state": PubkeyField(),
    "st_sol_mint": PubkeyField(),
    "admin_authority": PubkeyField(),
    # exchange rate
    "computed_at": IntField(bytes_length=8),
    "txt_sol_supply": IntField(bytes_length=8),
    "pool_value": IntField(bytes_length=8),
    # config
    "min_ltv": IntField(bytes_length=8),
    "max_ltv": IntField(bytes_length=8),
    "profit_percent": IntField(bytes_length=8),
    "profit_calc_interval": IntField(bytes_length=8),
    "max_pool_value": IntField(bytes_length=8),
    "profit_wallet": PubkeyField(),
    "_future_padding": TabulationField(bytes_length=288),
}
