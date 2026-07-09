import requests
import time
import base64

# Leer imagen dummy
b64_img = "data:image/gif;base64,R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw=="

print("Llamando a http://localhost:8000/api/v1/scan/")
start = time.time()
try:
    resp = requests.post(
        "http://localhost:8000/api/v1/scan/",
        json={"image_base64": b64_img},
        timeout=60
    )
    print(f"Status: {resp.status_code}")
    print("Response:", resp.json())
except Exception as e:
    print(f"Time: {time.time()-start}")
    print(f"Error: {e}")
