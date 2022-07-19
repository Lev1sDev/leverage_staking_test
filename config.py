from betterconf import Config, field
from betterconf.config import EnvironmentProvider
from dotenv import load_dotenv
from solana.publickey import PublicKey

load_dotenv()


class PublicKeyProvider(EnvironmentProvider):
    def get(self, name: str) -> PublicKey:
        val = super().get(name)
        try:
            val = int(val)
        except ValueError:
            val = str(val)

        return PublicKey(val)


class LSConfig(Config):
    __provider = EnvironmentProvider()
    __public_key_provider = PublicKeyProvider()

    validator = field('VALIDATOR', provider=__provider)
    solana_solana_cli = field('PATH_SOLANA_CLI', provider=__provider)
    leverage_staking_state = field('LEVERAGE_STAKING_STATE',
                                   provider=__public_key_provider)
    sol_wallet = field('SOL_WALLET', provider=__public_key_provider)
    solend_obligation = field('SOLEND_OBLIGATION', provider=__public_key_provider)
    funding_account = field('FUNDING_ACCOUNT', provider=__public_key_provider)
    txt_sol_mint_account = field('TXT_SOL_MINT_ACCOUNT', provider=__public_key_provider)
    st_sol_mint_account = field('ST_SOL_MINT_ACCOUNT', provider=__public_key_provider)
    system_program = field('SYSTEM_PROGRAM', provider=__public_key_provider)
    program_id = field('PROGRAM_ID', provider=__public_key_provider)
    spl_token_program = field('SPL_TOKEN_PROGRAM', provider=__public_key_provider)
    solend_program = field('SOLEND_PROGRAM', provider=__public_key_provider)
    rent_sysvar = field('RENT_SYSVAR', provider=__public_key_provider)
    clock_sysvar = field('CLOCK_SYSVAR', provider=__public_key_provider)


cfg = LSConfig()
