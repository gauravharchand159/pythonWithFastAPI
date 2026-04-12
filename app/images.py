from dotenv import load_dotenv
from imagekitio import ImageKit
import os

load_dotenv()

private_key = os.getenv("IMAGEKIT_PRIVATE_KEY")

if not private_key:
    raise RuntimeError("Missing IMAGEKIT_PRIVATE_KEY")

imagekit = ImageKit(
    private_key=private_key
)