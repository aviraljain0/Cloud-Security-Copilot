import os
from dotenv import load_dotenv
from google import genai

# RAG imports
from rag.copilot import ask_copilot
from rag.rag_engine import build_vector_store

load_dotenv()

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "gemini-1.5-pro"   # Safe and stable

# -----------------------------
# 🧠 Hybrid AI Copilot Function
# -----------------------------
def ask_copilot_with_ai(query):

    prompt = f"""
You are a Cloud Security Copilot AI.

User Query:
{query}

Answer clearly and professionally.
If the query is about cloud security or cost optimization,
provide actionable recommendations.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        # Extract text safely
        return response.candidates[0].content.parts[0].text

    except Exception as e:
        print("⚠️ Gemini failed:", e)

        # 🔁 Fallback to RAG
        return ask_copilot(query)


# -----------------------------
# 💬 Chat Interface
# -----------------------------
def start_chat(final_results):

    # Build RAG knowledge base
    build_vector_store(final_results)

    print("\n==============================")
    print("🤖 Cloud Security Copilot Chat")
    print("==============================")

    while True:
        query = input("\n💬 Ask something (type 'exit' to quit): ")

        if query.lower() == "exit":
            print("👋 Exiting Copilot...")
            break

        response = ask_copilot_with_ai(query)

        print("\n🤖 Copilot Answer:\n")
        print(response)