from app import model, vectorizer, analyze_advanced_tone

def test_prediction(text):
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)[0]
    emotion, lang = analyze_advanced_tone(text)
    print(f"Text: '{text}'")
    print(f"  Result: {prediction}")
    print(f"  Emotion: {emotion}")
    print(f"  Language: {lang}")
    print("-" * 40)

edge_cases = [
    "I am not happy with you", # Negated positive
    "You are amazing... NOT!",  # Sarcasm with negation
    "Don't kill the mood",      # Idiom/Phrase
    "I will kill for a slice of cake", # Figurative
    "Shut up and dance with me", # Non-bullying command
    "You're a genius (sarcastic)", # Subtle sarcasm
    "I hate it when you're sad", # Negative word but supportive
    "You are doing a terrible job of being a loser", # Double negative/Confusing
]

print("Running Comprehensive Edge Case Testing...\n")
for case in edge_cases:
    test_prediction(case)
