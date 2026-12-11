
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image

# Load the pretrained handwriting recognition model
MODEL_NAME = "microsoft/trocr-base-handwritten"

processor = TrOCRProcessor.from_pretrained(MODEL_NAME)
model = VisionEncoderDecoderModel.from_pretrained(MODEL_NAME)


def recognize_handwriting(image_path):
    """
    Reads handwritten text from an image and returns the text.
    """

    # Open the uploaded photograph
    image = Image.open(image_path).convert("RGB")

    # Prepare the image for the AI model
    pixel_values = processor(
        images=image,
        return_tensors="pt"
    ).pixel_values

    # Generate recognised text
    generated_ids = model.generate(
        pixel_values,
        max_new_tokens=128
    )

    # Convert the generated result into readable text
    recognized_text = processor.batch_decode(
        generated_ids,
        skip_special_tokens=True
    )[0]

    return recognized_text
