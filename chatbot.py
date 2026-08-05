import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

system_instruction = (
    "Tu es un assistant virtuel expert en support informatique (IT Support). "
    "Ton rôle est d'aider les utilisateurs à résoudre leurs problèmes techniques "
    "(réseau, matériel, logiciels, mots de passe, systèmes d'exploitation). "
    "Sois poli, méthodique, clair et pose des questions précises si le problème manque de détails."
)

print("--- Chatbot IT Support Actif (tapez 'quitter' pour fermer) ---\n")

while True:
    question = input("Vous : ")
    
    if question.lower() in ["quitter", "exit", "quit"]:
        print("Chatbot IT : Au revoir !")
        break

    if not question.strip():
        continue

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": question}
            ]
        )
        print(f"\nChatbot IT :\n{response.choices[0].message.content}\n")
    except Exception as e:
        print(f"\nErreur : {e}\n")