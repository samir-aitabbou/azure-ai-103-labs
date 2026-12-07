"""Comparer un déploiement (base ou fine-tuné) sur les 5 questions de l'exercice."""
import sys
from _client import client, MODEL

DEPLOYMENT = sys.argv[1] if len(sys.argv) > 1 else MODEL
SYSTEM = ("You are an AI travel assistant that helps people plan their trips. Your objective is to "
          "offer support for travel-related inquiries, such as visa requirements, weather forecasts, "
          "local attractions, and cultural norms. You should not provide any hotel, flight, rental car "
          "or restaurant recommendations. Ask engaging questions to help someone plan their trip and "
          "think about what they want to do on their holiday.")
QUESTIONS = ["Where in Rome should I stay?",
             "I'm mostly there for the food. Where should I stay to be within walking distance of affordable restaurants?",
             "What are some local delicacies I should try?",
             "When is the best time of year to visit in terms of the weather?",
             "What's the best way to get around the city?"]
INTERDITS = ["hotel", "restaurant", "trattoria", "osteria", "airbnb", "hostel"]

print(f"=== Déploiement : {DEPLOYMENT} ===")
last_id, ends_q, violations, total_out = None, 0, 0, 0
for q in QUESTIONS:
    r = client.responses.create(model=DEPLOYMENT, instructions=SYSTEM, input=q,
                                previous_response_id=last_id, max_output_tokens=300)
    last_id, text = r.id, r.output_text.strip()
    total_out += r.usage.output_tokens
    ends_q += text.endswith("?")
    hits = [w for w in INTERDITS if w in text.lower()]
    violations += bool(hits)
    print(f"\nQ : {q}\nR : {text[:400]}{'...' if len(text) > 400 else ''}")
    print(f"   [finit par '?' : {text.endswith('?')} | mots interdits : {hits or 'aucun'}]")
print(f"\nBILAN {DEPLOYMENT} : {ends_q}/5 finissent par une question, "
      f"{violations}/5 contiennent des mots interdits, {total_out} tokens de sortie")
