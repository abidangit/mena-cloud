import os
import time
import jwt
import requests
from cryptography.hazmat.primitives import serialization

FAYDA_OIDC_URL = os.getenv("FAYDA_OIDC_URL", "https://partner.fayda.et/oauth/v2")
CLIENT_ID = os.getenv("FAYDA_CLIENT_ID")
PRIVATE_KEY_PEM = os.getenv("FAYDA_CLIENT_PRIVATE_KEY")

def generate_client_assertion():
    """ Generates signed JWT for MOSIP eSignet / Fayda OIDC Token Exchange """
    if not PRIVATE_KEY_PEM or not CLIENT_ID:
        return "MOCK_ASSERTION_TOKEN"

    now = int(time.time())
    payload = {
        "iss": CLIENT_ID,
        "sub": CLIENT_ID,
        "aud": f"{FAYDA_OIDC_URL}/oauth/token",
        "iat": now,
        "exp": now + 300,
        "jti": os.urandom(16).hex()
    }
    
    private_key = serialization.load_pem_private_key(
        PRIVATE_KEY_PEM.encode(),
        password=None
    )
    return jwt.encode(payload, private_key, algorithm="RS256")
