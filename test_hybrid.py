import json
from app import app
import numpy as np

def test_app_predict(text):
    with app.test_client() as client:
        response = client.post('/predict', json={'text': text})
        data = json.loads(response.data)
        print(f"Text: '{text}'")
        print(f"  Result: {data['result']}")
        print(f"  Emotion: {data['sentiment']}")
        print(f"  Confidence: {data['confidence']}%")
        print("-" * 30)

test_cases = [
    "You are NOT a loser",
    "I love how stupid you are",
    "You are killing it!",
    "Wow, you are so smart... for an idiot",
    "Shut up and listen",
    "You are not amazing"
]

print("Running Hybrid Prediction Verification...\n")
for t in test_cases:
    test_app_predict(t)
