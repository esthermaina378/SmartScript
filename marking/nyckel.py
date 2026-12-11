
import os
import base64
import mimetypes
import requests

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

CLIENT_ID = os.getenv("NYCKEL_CLIENT_ID")
CLIENT_SECRET = os.getenv("NYCKEL_CLIENT_SECRET")
FUNCTION_ID = os.getenv("NYCKEL_FUNCTION_ID")


def check_handwriting(image_source):

    # Get access token
    token_response = requests.post(
        "https://www.nyckel.com/connect/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "client_credentials"
        },
        timeout=30
    )
    token_response.raise_for_status()
    token = token_response.json()["access_token"]

    # Read the image
    if hasattr(image_source, "read"):
        image_bytes = image_source.read()
        image_name = getattr(image_source, "name", "image.jpg")
        mime_type = getattr(image_source, "content_type", None)
        if not mime_type:
            mime_type = mimetypes.guess_type(image_name)[0]
    else:
        image_path = Path(image_source)
        image_bytes = image_path.read_bytes()
        mime_type = mimetypes.guess_type(str(image_path))[0]

    mime_type = mime_type or "image/jpeg"

    encoded_image = base64.b64encode(image_bytes).decode("utf-8")
    image_data = f"data:{mime_type};base64,{encoded_image}"

    # Send image to Nyckel
    response = requests.post(
        f"https://www.nyckel.com/v1/functions/{FUNCTION_ID}/invoke",
        headers={"Authorization": f"Bearer {token}"},
        json={"data": image_data},
        timeout=60
    )

    response.raise_for_status()
    return response.json()
