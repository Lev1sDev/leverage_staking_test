from betterconf import Config, field
from betterconf.config import EnvironmentProvider
from dotenv import load_dotenv

load_dotenv()


class LSConfig(Config):
    __provider = EnvironmentProvider()

    validator_path = field('VALIDATOR_PATH', provider=__provider)
    solana_cli_path = field('SOLANA_CLI_PATH', provider=__provider)


cfg = LSConfig()
