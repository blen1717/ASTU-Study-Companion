
from dotenv import load_dotenv
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

# Read the API key from .env
load_dotenv()

print("STEP 1: Connecting to Google...", flush=True)

try:
    embed_model = GoogleGenAIEmbedding(
        model_name="gemini-embedding-2-preview"
    )

    print("STEP 2: Model initialized!", flush=True)

    embedding = embed_model.get_text_embedding(
        "Deep learning is a subset of machine learning."
    )

    print("STEP 3: Embedding generated!", flush=True)
    print("Vector dimensions:", len(embedding))
    print("First five values:", embedding[:5])

except Exception as e:
    print("ERROR:", repr(e))
