from dotenv import load_dotenv
load_dotenv()
def build_auth_headers():
    import os

    api_key = os.getenv("API_KEY")
    token = os.getenv("AUTH_TOKEN")

    if api_key and token:
        raise ValueError("Only one auth method allowed")

    if api_key:
        return {"X-Api-Key": api_key}
    elif token:
        return {"Authorization": f"Bearer {token}"}
    else:
        raise ValueError("No authentication provided")

    