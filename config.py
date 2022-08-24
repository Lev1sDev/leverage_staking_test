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


class CredsFileProvider(EnvironmentProvider):
    def get(self, name: str):
        file_name = super().get(name)
        return os.path.join(CREDS_DIR, file_name)


class LSConfig(Config):
    __provider = EnvironmentProvider()
    __public_key_provider = PublicKeyProvider()
    __keypair_provider = KeyPairProvider()
    __file_provider = CredsFileProvider()

    validator = field('VALIDATOR', provider=__provider)
    ls_program = field('LS_PROGRAM', provider=__keypair_provider)
    solend_program = field('SOLEND_PROGRAM', provider=__keypair_provider)
    spl_record = field('SPL_RECORD', provider=__keypair_provider)

    main_net_url = "http://api.mainnet-beta.solana.com"

    pyth_mock_path = field('PYTH_MOCK_PATH', provider=__file_provider)
    solend_mock_path = field('SOLEND_MOCK_PATH', provider=__file_provider)

    sol_ref_addr = field('SOL_REF_ADDR', provider=__public_key_provider)
    sol_ref_product = field('SOL_REF_PRODUCT', provider=__public_key_provider)

    st_sol_ref_addr = field('ST_SOL_REF_ADDR', provider=__public_key_provider)
    st_sol_ref_product = field('ST_SOL_REF_PRODUCT', provider=__public_key_provider)

    st_sol_swap_queue = field('ST_SOL_SWAP_QUEUE', provider=__public_key_provider)
    ldo_swap_queue = field('LDO_SWAP_QUEUE', provider=__public_key_provider)
    lido_id = field('LIDO_ID', provider=__public_key_provider)
    lido_state = field('LIDO_STATE', provider=__public_key_provider)


cfg = LSConfig()
