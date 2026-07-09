import base64
import time
from app.services.local_vision import analyze_food_image_local

# Real valid 1x1 base64 GIF image
b64_img = "data:image/gif;base64,R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw=="

print("STARTING TEST")
start_time = time.time()
res = analyze_food_image_local(b64_img, None)
end_time = time.time()

print(f"Time taken: {end_time - start_time} seconds")
print(res)
