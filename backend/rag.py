from dotenv import load_dotenv
from llama_index.core import Settings, StorageContext, load_index_from_storage
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.llms.google_genai import GoogleGenAI

load_dotenv()

Settings.embed_model = GoogleGenAIEmbedding()
llm = GoogleGenAI(model="gemini-3.5-flash-lite")
Settings.llm = llm

_index = None

def get_index():
    global _index
    if _index is None:
        _index = load_index_from_storage(
            StorageContext.from_defaults(persist_dir="storage")
        )
    return _index

def search_notes_full(question: str, top_k: int = 3):
    nodes = get_index().as_retriever(similarity_top_k=top_k).retrieve(question)
    parts, sources = [], []
    for n in nodes:
        meta = n.node.metadata
        fname = meta.get("file_name", "notes")
        page = meta.get("page_label")
        label = f"{fname} p.{page}" if page else fname
        parts.append(f"[Source: {label}]\n{n.node.get_content()}")
        sources.append({"file": fname, "page": page})
    return "\n\n".join(parts), sources


def search_notes(question: str, top_k: int = 3) -> str:
    return search_notes_full(question, top_k)[0]