import os
import json
from datetime import datetime
import tkinter as tk
from tkinter import ttk, scrolledtext
from dotenv import load_dotenv
from openai import OpenAI

# Initialisation
load_dotenv()
client = OpenAI()

class ITChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Support IT - Assistant Technique")
        self.root.geometry("600x700")

        # 1. Mémoire de conversation (Historique pour OpenAI)
        self.history = [
            {"role": "system", "content": "Tu es un technicien informatique N2 expert, courtois et très structuré. Propose des solutions claires étape par étape aux problèmes IT."}
        ]

        # 2. Charger la base de connaissances
        self.kb = self.load_knowledge_base()

        # 3. Fichier d'enregistrement des conversations
        self.log_file = "chat_history.txt"

        # Construction de l'interface graphique
        self.build_ui()

    def load_knowledge_base(self):
        if os.path.exists("knowledge_base.json"):
            with open("knowledge_base.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def build_ui(self):
        # Zone d'affichage des messages
        self.chat_display = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, state='disabled', font=("Arial", 10))
        self.chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Zone d'entrée de texte
        input_frame = ttk.Frame(self.root)
        input_frame.pack(padx=10, pady=10, fill=tk.X)

        self.user_entry = ttk.Entry(input_frame, font=("Arial", 11))
        self.user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.user_entry.bind("<Return>", lambda event: self.send_message())

        send_button = ttk.Button(input_frame, text="Envoyer", command=self.send_message)
        send_button.pack(side=tk.RIGHT)

        self.append_chat("System", "Bienvenue sur le Support IT. Comment puis-je vous aider ?")

    def append_chat(self, author, message):
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, f"{author}: {message}\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state='disabled')
        
        # Enregistrer la conversation dans un fichier
        self.save_log(author, message)

    def save_log(self, author, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {author}: {message}\n")

    def search_kb(self, query):
        query_lower = query.lower()
        for key, value in self.kb.items():
            if key in query_lower:
                return value
        return None

    def send_message(self):
        user_text = self.user_entry.get().strip()
        if not user_text:
            return

        self.user_entry.delete(0, tk.END)
        self.append_chat("Vous", user_text)

        # Mémoriser la question utilisateur
        self.history.append({"role": "user", "content": user_text})

        # Consultation de la base de connaissances
        kb_solution = self.search_kb(user_text)
        
        try:
            # Préparation du contexte pour OpenAI avec la base de connaissances si trouvée
            messages_to_send = list(self.history)
            if kb_solution:
                messages_to_send.append({
                    "role": "system", 
                    "content": f"[Information BDD IT] Solution interne recommandée : {kb_solution}"
                })

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages_to_send
            )
            
            bot_reply = response.choices[0].message.content
            
            # Mémoriser la réponse du bot pour maintenir la mémoire du dialogue
            self.history.append({"role": "assistant", "content": bot_reply})
            self.append_chat("Technicien IT", bot_reply)

        except Exception as e:
            self.append_chat("Erreur", f"Impossible de contacter l'API : {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ITChatbotGUI(root)
    root.mainloop()