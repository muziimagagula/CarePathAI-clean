from PIL import Image
import numpy as np
import random
import io

# Simulated skin condition labels
SKIN_CONDITIONS = [
    "Eczema", "Psoriasis", "Acne", "Rosacea",
    "Melanoma", "Fungal Infection", "Allergic Reaction",
    "Cold Sores", "Vitiligo", "Normal (No condition detected)"
]


def diagnose_image(image_file):
    try:
        # Load and process the image
        image = Image.open(image_file).convert("RGB")
        image_array = np.array(image)

        # Simulated AI diagnosis (you’ll replace this with a real ML model later)
        condition = random.choice(SKIN_CONDITIONS[:-1])
        confidence = round(random.uniform(70, 99), 2)

        # Basic pixel check (dummy check for white area = "normal skin")
        avg_brightness = np.mean(image_array)
        if avg_brightness > 200:
            condition = "Normal (No visible skin condition)"
            confidence = 95.0

        return f"🩺 **Diagnosis:** {condition}\n✅ **Confidence:** {confidence}%"

    except Exception as e:
        return f"❌ Error processing image: {e}"