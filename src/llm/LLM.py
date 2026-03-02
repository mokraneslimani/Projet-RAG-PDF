import os
import google.generativeai as genai


def get_gemini_model():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY manquant. Definis la variable d'environnement avant de lancer l'application.")

    genai.configure(api_key=api_key)

    # Selectionne automatiquement un modele qui supporte generateContent.
    # Evite les erreurs 404 si un ancien nom de modele n'est plus disponible.
    for m in genai.list_models():
        methods = getattr(m, "supported_generation_methods", [])
        if "generateContent" in methods:
            return genai.GenerativeModel(m.name)

    raise RuntimeError("Aucun modele Gemini compatible generateContent n'a ete trouve pour cette cle API.")


def build_prompt(question, contexte_extraits):
    return f"""
Tu es un assistant expert. Utilise les extraits suivants pour répondre à la question.
Si la réponse n'est pas dans le texte, dis que tu ne sais pas, n'invente pas d'informations.

CONTEXTE :
{contexte_extraits}

QUESTION :
{question}

RÉPONSE :
"""


def ask_gemini(question, contexts):
    llm_model = get_gemini_model()
    contexte_extraits = "\n\n".join(contexts)
    prompt = build_prompt(question, contexte_extraits)
    response = llm_model.generate_content(prompt)
    return response.text
