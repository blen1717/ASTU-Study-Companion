
import streamlit as st
from dotenv import load_dotenv

from llama_index.core import (
    Settings,
    StorageContext,
    load_index_from_storage,
    PromptTemplate
)

from llama_index.embeddings.fastembed import FastEmbedEmbedding
from llama_index.llms.google_genai import GoogleGenAI

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="ASTU Study Companion",
    page_icon="🎓",
    layout="centered"
)

# Load the RAG system only once
@st.cache_resource
def load_chatbot():

    Settings.embed_model = FastEmbedEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
    )

    Settings.llm = GoogleGenAI(
        model="gemini-3.5-flash-lite"
    )

    storage_context = StorageContext.from_defaults(
        persist_dir="storage"
    )

    index = load_index_from_storage(storage_context)

    prompt = PromptTemplate(
        "You are ASTU Study Companion, an educational assistant.\n"
        "Answer using only the provided lecture-note context.\n"
        "Explain concepts clearly and simply for university students.\n"
        "If the answer is not in the context, say that the available "
        "lecture notes do not contain enough information.\n\n"
        "Context:\n{context_str}\n\n"
        "Question: {query_str}\n"
        "Answer:"
    )

    query_engine = index.as_query_engine(
        similarity_top_k=3,
        text_qa_template=prompt
    )

    return query_engine


# Application design
st.title("🎓 ASTU Study Companion")

st.write(
    "Your AI-powered study assistant. "
    "Ask questions about your lecture notes and learn more effectively."
)

st.divider()

# Load chatbot
try:
    query_engine = load_chatbot()
    st.success("Study Companion is ready!")

except Exception as e:
    st.error(f"Could not load the chatbot: {e}")
    st.stop()

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("sources"):
            with st.expander("View sources"):
                for source in message["sources"]:
                    st.write(source)

# Accept a new question
question = st.chat_input("Ask a question about your lecture notes...")

if question:

    # Display student question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate answer
    with st.chat_message("assistant"):

        with st.spinner("Searching your lecture notes..."):

            try:
                response = query_engine.query(question)

                answer = str(response)

                sources = []

                for source in response.source_nodes:
                    metadata = source.node.metadata

                    filename = metadata.get(
                        "file_name",
                        metadata.get("file_path", "Lecture notes")
                    )

                    if filename not in sources:
                        sources.append(filename)

                st.markdown(answer)

                if sources:
                    with st.expander("View sources"):
                        for source in sources:
                            st.write(f"📄 {source}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:
                st.error(f"Something went wrong: {e}")
