import os
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds

load_dotenv()

POLYMARKET_HOST = "https://clob.polymarket.com"
POLYGON_CHAIN_ID = 137


def get_client() -> ClobClient:
    """Returns authenticated Polymarket CLOB client."""
    _check_env()
    creds = ApiCreds(
        api_key=os.environ["POLY_API_KEY"],
        api_secret=os.environ["POLY_API_SECRET"],
        api_passphrase=os.environ["POLY_API_PASSPHRASE"],
    )
    return ClobClient(
        host=POLYMARKET_HOST,
        key=os.environ["PRIVATE_KEY"],
        chain_id=POLYGON_CHAIN_ID,
        creds=creds,
        signature_type=2,
    )


def _check_env():
    required = ["PRIVATE_KEY", "POLY_API_KEY", "POLY_API_SECRET", "POLY_API_PASSPHRASE"]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        raise EnvironmentError(f"Missing env vars: {', '.join(missing)}")
