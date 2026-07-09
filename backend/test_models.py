import os
from google import genai

client = genai.Client(api_key="AIzaSyCb9TuYust-bOe41goTkfM1M5M45u37aLQ")
try:
    for model in client.models.list_models():
        print(model.name)
except Exception as e:
    print("Error:", e)
