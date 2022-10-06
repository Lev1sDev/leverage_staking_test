import enum
import json
import os
from typing import Union, Type

from betterconf import Config, field
from betterconf.config import EnvironmentProvider
from dotenv import load_dotenv
from solana.keypair import Keypair
from solana.publickey import PublicKey

load_dotenv()


class ProjectEnvType(enum.Enum):
    ALL = 'ALL'  # Run all tests
    MAIN = 'MAIN'  # Run only leveraged staking contract tests
    DEX = 'DEX'  # Run only DEX connector tests


ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_DIR = os.path.join(ROOT_DIR, '.creds')
ENV_TYPE = ProjectEnvType(os.getenv('PROJECT_ENV_TYPE', 'ALL'))


class PublicKeyProvider(EnvironmentProvider):
    def get(self, name: str) -> PublicKey:
        val = super().get(name)
        try:
            val = int(val)
        except ValueError:
            val = str(val)

        return PublicKey(val)


class PublicKeyFromFileProvider(EnvironmentProvider):
    def get(self, name: str) -> PublicKey:
        file_name = super().get(name)
        with open(os.path.join(CREDS_DIR, file_name)) as f:
            raw_str = f.read().strip()
            return PublicKey(raw_str)


class KeyPairProvider(EnvironmentProvider):
    def get(self, name: str) -> Keypair:
        file_name = super().get(name)
        with open(os.path.join(CREDS_DIR, file_name)) as f:
            return Keypair.from_seed(json.loads(f.read())[:32])


class CredsFileProvider(EnvironmentProvider):
    def get(self, name: str):
        file_name = super().get(name)
        return os.path.join(CREDS_DIR, file_name)


class BoolProvider(EnvironmentProvider):
    def get(self, name: str):
        val = super().get(name)
        return val == 'true'


class EnumProvider(EnvironmentProvider):
    def __init__(self, enum_class: Type[enum.Enum]):
        self.enum_class = enum_class

    def get(self, name: str):
        val = super().get(name)
        return self.enum_class(val)


class BaseConfig(Config):
    validator = field('VALIDATOR', provider=EnvironmentProvider())
    host_identity = field('HOST_IDENTITY', provider=KeyPairProvider())
    project_env_type = field('PROJECT_ENV_TYPE', provider=EnumProvider(ProjectEnvType))


class LSConfig(BaseConfig):
    use_pre_init_config = field('USE_PRE_INIT_CONFIG', default=False, provider=BoolProvider())

    validator = field('VALIDATOR', provider=EnvironmentProvider())

    host_identity = field('HOST_IDENTITY', provider=KeyPairProvider())
    program_version = field('PROGRAM_VERSION', provider=EnvironmentProvider())
    ls_program = field('LS_PROGRAM', provider=KeyPairProvider())
    ls_config = field('LS_CONFIG', provider=CredsFileProvider())

    solend_program = field('SOLEND_PROGRAM', provider=KeyPairProvider())
    spl_record = field('SPL_RECORD', provider=KeyPairProvider())

    main_net_url = field('MAIN_NET_URL', default="http://api.mainnet-beta.solana.com")

    pyth_mock_path = field('PYTH_MOCK_PATH', provider=CredsFileProvider())
    solend_mock_path = field('SOLEND_MOCK_PATH', provider=CredsFileProvider())

    sol_ref_addr = field('SOL_REF_ADDR', provider=PublicKeyProvider())
    sol_ref_product = field('SOL_REF_PRODUCT', provider=PublicKeyProvider())

    st_sol_ref_addr = field('ST_SOL_REF_ADDR', provider=PublicKeyProvider())
    st_sol_ref_product = field('ST_SOL_REF_PRODUCT', provider=PublicKeyProvider())

    lido_id = field('LIDO_ID', provider=PublicKeyProvider())
    lido_state = field('LIDO_STATE', provider=PublicKeyProvider())


class DexConfig(BaseConfig):
    dex_configs = field('DEX_CONFIGS', provider=CredsFileProvider())
    dex_program = field('DEX_PROGRAM', provider=KeyPairProvider())

    dex_primary_mint = field('DEX_PRIMARY_MINT', provider=PublicKeyFromFileProvider())
    dex_secondary_mint = PublicKey("So11111111111111111111111111111111111111112")

    dex_primary_pyth_feed = field('DEX_PRIMARY_PYTH_FEED', provider=PublicKeyFromFileProvider())
    dex_secondary_pyth_feed = field('DEX_SECONDARY_PYTH_FEED', provider=PublicKeyFromFileProvider())


class CommonConfig(LSConfig, DexConfig):
    pass


cfg: Union[LSConfig, DexConfig, CommonConfig]

if ENV_TYPE == ProjectEnvType.ALL:
    cfg = CommonConfig()
elif ENV_TYPE == ProjectEnvType.MAIN:
    cfg = LSConfig()
elif ENV_TYPE == ProjectEnvType.DEX:
    cfg = DexConfig()
else:
    raise ValueError('Incorrect ENV_TYPE: Choose between MAIN, DEX or ALL')
