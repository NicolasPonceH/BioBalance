import os
import requests
import json

PAT = '83c513958a9641babd84bb09cea273b0'
USER_ID = 'clarifai'
APP_ID = 'main'
MODEL_ID = 'food-item-v1-recognition'
MODEL_VERSION_ID = '1d5fd481e0cf4826aa72cc1dd1c6e158'
IMAGE_URL = 'https://samples.clarifai.com/food.jpg'

headers = {
    "Authorization": f"Key {PAT}",
    "Content-Type": "application/json"
}

data = {
    "user_app_id": {
        "user_id": USER_ID,
        "app_id": APP_ID
    },
    "inputs": [
        {
            "data": {
                "image": {
                    "url": IMAGE_URL
                }
            }
        }
    ]
}

url = f"https://api.clarifai.com/v2/users/{USER_ID}/apps/{APP_ID}/models/{MODEL_ID}/outputs"

response = requests.post(url, headers=headers, json=data)

print(f"Status: {response.status_code}")
if response.status_code == 200:
    print("Success! Key works.")
else:
    print(response.text)
