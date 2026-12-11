
import os
import requests

API_KEY = os.getenv("CURSIVETOTEXT_API_KEY")

IMAGE_PATH = "marking/dataset/handwritten/wr2.jpeg"

if not API_KEY:
    print("API key not found.")
    exit()

try:
    with open(IMAGE_PATH, "rb") as image:
        response = requests.post(
            "https://www.cursivetotext.com/api/v1/recognize",
            headers={
                "Authorization": f"Bearer {API_KEY}"
            },
            files={
                "image": image
            },
            timeout=60
        )

    if response.status_code == 200:
        result = response.json()

        print("\n--- RECOGNIZED HANDWRITING ---")
        print(result.get("text", "No text found"))

        print("\nConfidence:", result.get("confidence"))
        print("Remaining free calls:",
              result.get("usage", {}).get("remaining"))

    else:
        print("OCR request failed:", response.status_code)
        print(response.text)

except FileNotFoundError:
    print("Sample image not found. Check IMAGE_PATH.")

except requests.RequestException as error:
    print("Connection error:", error)
