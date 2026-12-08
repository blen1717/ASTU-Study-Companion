
from dotenv import load_dotenv
from llama_index.core import (
    Settings,
    StorageContext,
    load_index_from_storage
)
from llama_index.embeddings.fastembed import FastEmbedEmbedding
from llama_index.llms.google_genai import GoogleGenAI

# Load API key
load_dotenv()

print("STEP 1: Connecting to Gemini...", flush=True)

# Configure the same embedding model used to build the index
Settings.embed_model = FastEmbedEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

# Configure Gemini as the answer-generating model
Settings.llm = GoogleGenAI(
    model="gemini-3.5-flash-lite"
)

print("STEP 2: Loading saved knowledge index...", flush=True)

storage_context = StorageContext.from_defaults(
    persist_dir="storage"
)

index = load_index_from_storage(storage_context)

print("STEP 3: Preparing chatbot...", flush=True)

query_engine = index.as_query_engine(
    similarity_top_k=3
)

while True:
    question = input("You: ")

    if question.lower().strip() == "exit":
        print("Goodbye!")
        break

    if not question.strip():
        continue

    try:
        response = query_engine.query(question)

        print("\nASTU Study Companion:")
        print(response)

        print("\nSources:")
        
        # Collect retrieved pages by PDF filename
        sources = {}

        for source in response.source_nodes:
            metadata = source.node.metadata

            filename = metadata.get("file_name", "Lecture notes")
            page = metadata.get("page_label")

            if page is not None:
               sources.setdefault(filename, []).append(int(page))

        # Display grouped page ranges
        print("\nSources:")

        for filename, pages in sources.items():
            pages = sorted(set(pages))

            ranges = []
            start = previous = pages[0]

            for page in pages[1:]:
              if page == previous + 1:
                  previous = page
              else:
                  ranges.append(
                      str(start) if start == previous
                    else f"{start}-{previous}"
                  )
                  start = previous = page

            ranges.append(
              str(start) if start == previous
              else f"{start}-{previous}"
            )

            print(f"- {filename} — Pages {', '.join(ranges)}")

        print()

    except Exception as e:
        print("\nError:", repr(e))
