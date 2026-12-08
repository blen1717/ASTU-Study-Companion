from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex,
    Settings,
    StorageContext,
    load_index_from_storage
)

from dotenv import load_dotenv
from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex,
    Settings
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.fastembed import FastEmbedEmbedding
# Load API key
load_dotenv()

print("STEP 1: Loading lecture notes...", flush=True)

documents = SimpleDirectoryReader(
    input_dir="data",
    required_exts=[".txt", ".pdf"],
    recursive=True
).load_data()

print(f"Documents loaded: {len(documents)}", flush=True)

# Split notes into chunks
print("STEP 2: Splitting documents...", flush=True)

splitter = SentenceSplitter(
    chunk_size=1024,
    chunk_overlap=100
)

nodes = splitter.get_nodes_from_documents(documents)

print(f"Chunks created: {len(nodes)}", flush=True)

# Configure Google embedding model
print("STEP 3: Loading Google embedding model...", flush=True)

Settings.embed_model = FastEmbedEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

print("Embedding model ready!", flush=True)

# Create vector index
print("STEP 4: Creating vector index...", flush=True)

index = VectorStoreIndex(nodes)
# Save index to disk
index.storage_context.persist(persist_dir="storage")

print("Vector index saved successfully!", flush=True)

print("Vector index created successfully!", flush=True)

# Test retrieval
print("STEP 5: Testing retrieval...", flush=True)

retriever = index.as_retriever(
    similarity_top_k=3
)

question = "What is deep learning?"

results = retriever.retrieve(question)

print("\nQUESTION:", question)

for i, result in enumerate(results):
    print(f"\n--- RESULT {i + 1} ---")
    print(result.node.get_content())
    print("Similarity score:", result.score)

print("\nRAG pipeline completed successfully!")
