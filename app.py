# app.py
import streamlit as st
import pandas as pd
from openai import OpenAI
import os
from dotenv import load_dotenv
import io

# Configuration de la page
st.set_page_config(
    page_title="Assistant Entrepôt",
    page_icon="📦",
    layout="wide"
)

# Titre principal
st.title("📦 Assistant de Gestion d'Entrepôt")
st.markdown("---")

# Sidebar pour la configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Option 1: Clé API directement (pour test)
    api_key = st.text_input("Clé API OpenAI", type="password", 
                           help="Entrez votre clé API OpenAI")
    
    # Option 2: Upload du fichier Excel
    st.header("📊 Données de l'entrepôt")
    uploaded_file = st.file_uploader("Chargez votre inventaire Excel", 
                                    type=['xlsx', 'xls'])
    
    if uploaded_file is not None:
        # Sauvegarder le fichier temporairement
        with open("temp_inventaire.xlsx", "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("✅ Fichier chargé avec succès!")

# Zone principale
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Posez votre question")
    
    # Initialisation de l'historique des messages
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Afficher l'historique des messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Zone de saisie pour la question
    if prompt := st.chat_input("Ex: Où se trouve le moteur électrique ?"):
        # Ajouter le message de l'utilisateur
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Traitement de la question
        with st.chat_message("assistant"):
            with st.spinner("Recherche en cours..."):
                try:
                    # Charger l'inventaire
                    if uploaded_file is not None:
                        df = pd.read_excel("temp_inventaire.xlsx")
                        
                        # Recherche directe
                        response = ""
                        question_lower = prompt.lower()
                        found = False
                        
                        for _, row in df.iterrows():
                            if str(row['article']).lower() in question_lower:
                                response = f"📍 **{row['article']}**\n\n"
                                response += f"📌 **Emplacement** : {row['emplacement']}\n"
                                response += f"📦 **Quantité** : {row['quantite']}\n"
                                if 'description' in df.columns and pd.notna(row['description']):
                                    response += f"📝 **Description** : {row['description']}"
                                found = True
                                break
                        
                        if not found and api_key:
                            # Utiliser OpenAI pour une réponse plus intelligente
                            client = OpenAI(api_key=api_key)
                            
                            # Préparer le contexte
                            contexte = "Voici l'inventaire de l'entrepôt :\n"
                            for _, row in df.iterrows():
                                contexte += f"- {row['article']}: {row['quantite']} à {row['emplacement']}\n"
                            
                            reponse_ia = client.chat.completions.create(
                                model="gpt-3.5-turbo",
                                messages=[
                                    {"role": "system", "content": f"Tu es un assistant d'entrepôt. {contexte}"},
                                    {"role": "user", "content": prompt}
                                ]
                            )
                            response = reponse_ia.choices[0].message.content
                        elif not found:
                            response = "❌ Je n'ai pas trouvé cet article dans l'inventaire."
                    else:
                        response = "⚠️ Veuillez d'abord charger un fichier Excel dans la barre latérale."
                    
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                except Exception as e:
                    st.error(f"Erreur : {str(e)}")

with col2:
    st.header("📋 Aperçu de l'inventaire")
    if uploaded_file is not None:
        df = pd.read_excel("temp_inventaire.xlsx")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Chargez votre fichier Excel pour voir l'inventaire")
    
    # Conseils d'utilisation
    st.markdown("---")
    st.header("💡 Exemples de questions")
    st.markdown("""
    - "Où se trouve la pièce X ?"
    - "Combien de moteurs avons-nous ?"
    - "Quels articles sont dans la zone A ?"
    - "Donne-moi tous les articles avec quantité < 5"
    """)
