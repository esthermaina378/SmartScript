
from pathlib import Path
from marking.nyckel import check_handwriting

BASE_DIR = Path(__file__).resolve().parent

folders = ["handwritten", "printed"]

for folder in folders:
    for image_path in (BASE_DIR / "marking" / "dataset" / folder).glob("*"):
        if image_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue

        print("\nTesting:", image_path.name)

        try:
            result = check_handwriting(image_path)
            print("Prediction:", result.get("labelName"))
            print("Confidence:", result.get("confidence"))
        except Exception as error:
            print("Error:", error)
