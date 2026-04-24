from app import model, vectorizer, analyze_advanced_tone

def test_prediction(text):
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)[0]
    emotion, lang = analyze_advanced_tone(text)
    print(f"Text: '{text}'")
    print(f"  Prediction: {prediction}")
    print(f"  Emotion: {emotion}")
    print(f"  Language: {lang}")
    print("-" * 30)

test_cases = [
    "You are a total loser and I hate you",
    "I'm killing it at work today!",
    "Great presentation, you are so smart",
    "You're a mistake, why are you here?",
    "I will kill for some ice cream",
    "Oh sure, you're a genius... not",
    "Shut up and go away",
]

print("Running NLP Model Verification...\n")
for case in test_cases:
    test_prediction(case)
