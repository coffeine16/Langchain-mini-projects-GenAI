import streamlit as st
import asyncio
import sys

# For Windows + asyncio + playwright compatibility
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import SeleniumURLLoader
from langchain_ollama import OllamaEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain import hub

load_dotenv()

# --- FIX: Use cache_resource for complex objects like chains ---
@st.cache_resource
def create_rag_chain(url):
    """Loads a document from a URL, creates a RAG chain, and returns it."""
    try:
        print(f"Processing URL with Selenium: {url}")
        loader = SeleniumURLLoader(urls=[url])
        docs = loader.load()

        if not docs:
            st.error("Failed to load the document. Please try a different URL.")
            return None

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(docs)

        embeddings = OllamaEmbeddings(model="llama3")
        vectorstore = FAISS.from_documents(documents=splits, embedding=embeddings)

        llm = ChatGroq(model="llama3-8b-8192", temperature=0)
        retrieval_qa_chat_prompt = hub.pull("langchain-ai/retrieval-qa-chat")
        combine_docs_chain = create_stuff_documents_chain(llm, retrieval_qa_chat_prompt)
        retrieval_chain = create_retrieval_chain(
            retriever=vectorstore.as_retriever(),
            combine_docs_chain=combine_docs_chain
        )
        return retrieval_chain
    except Exception as e:
        st.error(f"An error occurred: {e}")
        return None

# --- Streamlit App Interface (no changes here) ---

st.title("📰 News Article Analyzer")
st.write("Enter the URL of a news article and ask a question about its content.")

url = st.text_input("Article URL", key="url_input")
question = st.text_input("Your Question", key="question_input")

if st.button("Analyze Article", key="analyze_button"):
    if url and question:
        with st.spinner("Processing article and finding answer... This may take a moment."):
            rag_chain = create_rag_chain(url)

            if rag_chain:
                response = rag_chain.invoke({"input": question})
                st.success("Here is the answer:")
                st.write(response["answer"])
    else:
        st.warning("Please provide both a URL and a question.")