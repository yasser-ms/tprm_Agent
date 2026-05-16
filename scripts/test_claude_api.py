"""
Test minimal de connexion a l'API Claude.
Verifie que la cle fonctionne et qu'on peut envoyer/recevoir un message.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from anthropic import Anthropic
from src.config import get_api_key, get_model


def main():
    client = Anthropic(api_key=get_api_key())
    
    print("Test de connexion a l'API Anthropic...")
    response = client.messages.create(
        model=get_model(),
        max_tokens=100,
        messages=[
            {"role": "user", "content": "Reponds juste 'OK' si tu me recois."}
        ]
    )
    
    print(f"OK ! Reponse : {response.content[0].text}")
    print(f"Tokens utilises - input: {response.usage.input_tokens}, "
          f"output: {response.usage.output_tokens}")
    # Cout approximatif (Sonnet 4.6 : $3/$15 per MTok)
    cost = (response.usage.input_tokens * 3 + response.usage.output_tokens * 15) / 1_000_000
    print(f"Cout approximatif : ${cost:.6f}")


if __name__ == "__main__":
    main()