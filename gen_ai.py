import os
import requests
import replicate
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# --- Set Replicate API key ---
os.environ["REPLICATE_API_TOKEN"] = "REPLICATE_API_TOKEN"

# --- Function to upload one image to Uguu ---
def upload_to_uguu(path):
    with open(path, "rb") as f:
        response = requests.post("https://uguu.se/upload.php", files={"files[]": f})
    response.raise_for_status()
    result = response.json()
    print("DEBUG response:", result)
    return result["files"][0]["url"]

image_folder = "imgs"
uploaded_urls = []

for image_path in Path(image_folder).glob("*.jpg"):
    print(f"Uploading {image_path}...")
    url = upload_to_uguu(image_path)
    uploaded_urls.append(url)

print("✅ Uploaded image URLs:", uploaded_urls)

# --- Run Veo model with multiple images ---
input_data = {
    "image": uploaded_urls[1],  # pass list of image URLs
    "prompt": "Create a high-end cinematic smartwatch advertisement. "
              "Show close-ups of the watch, transitions to people using it in fitness, work, "
              "and outdoor scenes. Style should be futuristic, sleek, and Apple-like."
}

output = replicate.run("google/veo-3", input=input_data)

print("🎬 Model output:", output)

# --- Download final video ---
output_url = output[0] if isinstance(output, list) else output
r = requests.get(output_url)

with open("final_video.mp4", "wb") as f:
    f.write(r.content)

print("✅ Saved video as final_video.mp4")
