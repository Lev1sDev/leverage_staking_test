import enum
import json
import os
from typing import Type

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

        if not file_name:
            raise FileNotFoundError(f'File {name} not found')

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
    gas_wallet_path = field('GAS_WALLET', provider=CredsFileProvider())


class LSConfig(BaseConfig):
    ls_program_version = field('LS_PROGRAM_VERSION', provider=EnvironmentProvider())
    ls_program = field('LS_PROGRAM', provider=KeyPairProvider())
    ls_config = field('LS_CONFIG', provider=CredsFileProvider())
    ls_bot_mock_path = field('LS_BOT_MOCK_PATH', provider=CredsFileProvider())
    pyth_mock_path = field('PYTH_MOCK_PATH', provider=CredsFileProvider())
    spl_record = field('SPL_RECORD', provider=KeyPairProvider())
    sol_collateral_mint = field(
        'SOL_COLLATERAL_MINT', provider=PublicKeyFromFileProvider()
    )


class MainDexConfig(BaseConfig):
    dex_configs = field('DEX_CONFIGS', provider=CredsFileProvider())
    dex_program = field('DEX_PROGRAM', provider=KeyPairProvider())
    dex_primary_pyth_feed = field('DEX_PRIMARY_PYTH_FEED', provider=PublicKeyFromFileProvider())
    dex_secondary_pyth_feed = field('DEX_SECONDARY_PYTH_FEED', provider=PublicKeyFromFileProvider())
    dex_whirlpool_account = field('DEX_WHIRLPOOL_ACCOUNT', provider=PublicKeyFromFileProvider())
    dex_whirlpool_program = field('DEX_WHIRLPOOL_PROGRAM', provider=KeyPairProvider())


class CommonConfig(LSConfig, MainDexConfig):
    pass


cfg = CommonConfig()
