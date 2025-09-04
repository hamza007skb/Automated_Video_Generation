import os
import requests
# import replicate
from pathlib import Path


# --- Function to upload one image to Uguu ---
def upload_to_uguu(path):
    with open(path, "rb") as f:
        response = requests.post("https://uguu.se/upload.php", files={"files[]": f})
    response.raise_for_status()
    result = response.json()
    print("DEBUG response:", result)  # 👈 see full response
    return result["files"][0]["url"]


# --- Upload all images from a folder ---
image_folder = "imgs"   # change to your folder
uploaded_urls = []

for image_path in Path(image_folder).glob("*.jpg"):  # jpg/png etc.
    print(f"Uploading {image_path}...")
    url = upload_to_uguu(image_path)
    uploaded_urls.append(url)

print("✅ Uploaded image URLs:", uploaded_urls)