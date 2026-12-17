import time
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

load_dotenv()
Settings.embed_model = GoogleGenAIEmbedding()

documents = SimpleDirectoryReader(
    "data", required_exts=[".txt", ".pdf"], recursive=True
).load_data()
print("Documents loaded:", len(documents))

nodes = SentenceSplitter(chunk_size=1024, chunk_overlap=100).get_nodes_from_documents(documents)
print("Chunks created:", len(nodes))

index = VectorStoreIndex(nodes=[])   # start with an empty index
BATCH = 25                           # ~25 chunks per minute stays under the limit

for i in range(0, len(nodes), BATCH):
    batch = nodes[i:i + BATCH]
    while True:
        try:
            index.insert_nodes(batch)
            break
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print("Rate limit hit, waiting 60 seconds...")
                time.sleep(60)
            else:
                raise
    print(f"Embedded {min(i + BATCH, len(nodes))}/{len(nodes)}")
    time.sleep(55)                   # pause so the per-minute limit resets

index.storage_context.persist(persist_dir="storage")
print("Index saved to storage/")