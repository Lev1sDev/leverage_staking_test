import json
import os

from betterconf import Config, field
from betterconf.config import EnvironmentProvider
from dotenv import load_dotenv
from solana.keypair import Keypair
from solana.publickey import PublicKey

load_dotenv()

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_DIR = os.path.join(ROOT_DIR, '.creds')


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

    validator = field('VALIDATOR', provider=__provider)
    ls_config_path = field('LEVERAGED_STAKING_CONFIG_PATH')

    ls_program_id = field('LS_PROGRAM_ID', provider=__public_key_provider)
    fee_payer_account = field('FEE_PAYER_ACCOUNT', provider=__keypair_provider)

    init_ls_state = field('INIT_LEVERAGE_STAKING_STATE', provider=__public_key_provider)
    init_admin_authority = field('INIT_ADMIN_AUTHORITY', provider=__keypair_provider)


cfg = LSConfig()
