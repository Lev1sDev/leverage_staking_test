import json
import os

from betterconf import Config, field
from betterconf.config import EnvironmentProvider
from dotenv import load_dotenv
from solana.keypair import Keypair
from solana.publickey import PublicKey

load_dotenv()

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_DIR = os.path.join(ROOT_DIR, ".creds")


class PublicKeyProvider(EnvironmentProvider):
    def get(self, name: str) -> PublicKey:
        val = super().get(name)
        try:
            val = int(val)
        except ValueError:
            val = str(val)

        return PublicKey(val)


class KeyPairProvider(EnvironmentProvider):
    def get(self, name: str) -> Keypair:
        file_name = super().get(name)
        with open(os.path.join(CREDS_DIR, file_name)) as f:
            return Keypair.from_seed(json.loads(f.read())[:32])


class LSConfig(Config):
    __provider = EnvironmentProvider()
    __public_key_provider = PublicKeyProvider()
    __keypair_provider = KeyPairProvider()

    solana_solana_cli = field('PATH_SOLANA_CLI', provider=__provider)
    validator = field('VALIDATOR', provider=__provider)

    init_la_state = field('INIT_LEVERAGE_STAKING_STATE', provider=__public_key_provider)
    spl_token_program = field('SPL_TOKEN_PROGRAM', provider=__public_key_provider)
    rent_sysvar = field('RENT_SYSVAR', provider=__public_key_provider)
    clock_sysvar = field('CLOCK_SYSVAR', provider=__public_key_provider)
    program_id = field('PROGRAM_ID', provider=__public_key_provider)

    founder_keypair = field('FOUNDER_KEYPAIR_FILE_NAME', provider=__keypair_provider)
    admin_authority = field('ADMIN_AUTHORITY_FILE_NAME', provider=__keypair_provider)

    source_keypair = field('SOURCE_KEYPAIR_FILE_NAME', provider=__keypair_provider)
    target_keypair = field('TARGET_KEYPAIR_FILE_NAME', provider=__keypair_provider)

cfg = LSConfig()
