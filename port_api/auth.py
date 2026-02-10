from fastapi import Header, HTTPException

VALID_API_KEYS = {"test123"}

def verify_api_key(api_key: str = Header(..., alias="api-key")):
    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API Key")


