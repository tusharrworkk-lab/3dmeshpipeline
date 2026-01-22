import os

# API Keys (Should be set in environment variables)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MESHY_API_KEY = os.getenv("MESHY_API_KEY")

# Directory Settings
OUTPUT_DIR = "outputs"
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")
MESH_DIR = os.path.join(OUTPUT_DIR, "meshes")
SHOOT_DIR = os.path.join(OUTPUT_DIR, "photoshoots")

# Ensure directories exist
for d in [IMAGE_DIR, MESH_DIR, SHOOT_DIR]:
    os.makedirs(d, exist_ok=True)
