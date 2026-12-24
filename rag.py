# libraries
import os
from uuid import uuid4 # This will help us to generate unique identifiers for each URL.
from dotenv import load_dotenv # This will help us to load the environment variables from the .env file.
from pathlib import Path # This will help us to work with file paths.
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from langchain_community.document_loaders import UnstructuredURLLoader,WebBaseLoader # This will help us to load the web pages.
from langchain_text_splitters import RecursiveCharacterTextSplitter # This will help us to split the text into smaller chunks.
from langchain_groq import ChatGroq # This will help us to interact with the Groq API.
from langchain_chroma import Chroma # This will help us to store the data in a vector database.
from langchain_huggingface.embeddings import HuggingFaceEmbeddings # This will help us to generate embeddings for the text.

# initialization (llm, VectorDB)
load_dotenv() # Load the environment variables from the .env file.

CHUNK_SIZE = 1000 # This will help us to split the text into smaller chunks of 1000 characters.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2" # This will help us to generate embeddings for the text using the sentence-transformers model.
try:
    BASE_DIR = Path(__file__).parent  # This will help us to get the current directory of the file.
except NameError:
    BASE_DIR = Path.cwd()  # If __file__ is not defined, use the current working directory instead.
    
VECTORSTORE_DIR = BASE_DIR/"resources"/"vectorstore" # This will help us to store the data in a vector database in the resources/vectorstore directory.
COLLECTION_NAME = "web_assistant" # This will help us to store the data in a collection named web_assistant in the vector database.
llm = None


def get_groq_api_key():
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        return api_key

    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, StreamlitSecretNotFoundError) as error:
        raise RuntimeError(
            "Set GROQ_API_KEY in your .env file or Streamlit Community Cloud secrets."
        ) from error

    if not api_key:
        raise RuntimeError(
            "Set GROQ_API_KEY in your .env file or Streamlit Community Cloud secrets."
        )
    return api_key


# initialze the llm and vector database
def initialize_components():
    global llm
    
    if llm is None:
        llm = ChatGroq(
            api_key=get_groq_api_key(),
            model = "openai/gpt-oss-120b",
            temperature = 0.7,  
            max_tokens = 1000 # generate max 1000 tokens for each query.    
        )
    if "vector_store" not in st.session_state:
        if "rag_session_id" not in st.session_state:
            st.session_state["rag_session_id"] = str(uuid4())

        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs = {"trust_remote_code": True}  # mark this library as trusted to avoid any security issues when loading the model from HuggingFace.
        )

        # initialzie the vector database
        vector_store = Chroma(
            collection_name=COLLECTION_NAME,  # collections are just like tables in a database. Here we are creating a collection named web_assistant to store the data.
            embedding_function=embeddings,   # converting words to vectors
            persist_directory=VECTORSTORE_DIR / st.session_state["rag_session_id"]
            
        )     
        st.session_state["vector_store"] = vector_store

# This will help us to process the data.
# 1. Retrieve the unstructured data from the web pages using UnstructuredURLLoader and WebBaseLoader.
# 2. Split the data into smaller chunks using RecursiveCharacterTextSplitter.
# 3. embedding: convert to vectors
# 4. Store the embedded vector data in the chromadb
def process_urls(urls):
    # yield is similar to return statement but it will return a generator object instead of a single value. This will help us to process the urls one by one and return the status of each url.
    # yield start execution of function from the same place where it left/returned the last time. This will help us to process the urls one by one and return the status of each url.
    yield "Initializing components..."
    initialize_components()  # initialize the llm and vector database
    
    yield "Loading data from web URLs..."
    loader = UnstructuredURLLoader(urls=urls)  # load the data from the web pages using UnstructuredURLLoader.
    documents = loader.load()  # load the data from the web pages and store it in a list of documents.
    
    yield "Chunking the data..."
    splitter = RecursiveCharacterTextSplitter(
        # \n\n: paragraph, \n : new line, . : sentence, " " : word
        separators = ["\n\n", "\n", ".", " "],    # make the chunking meaningful by splitting the data into paragraphs, sentences and words.
        chunk_size=CHUNK_SIZE,  # passing the chunk size to the RecursiveCharacterTextSplitter to split the data into smaller chunks of 1000 characters.
        chunk_overlap= 100  # 100 character will be common between two chunks to avoid losing the context of the data when splitting the data into smaller chunks.
        
    )  # split the data into smaller chunks of 1000 characters using RecursiveCharacterTextSplitter.
    
    docs = splitter.split_documents(documents)  # split the data into smaller chunks of 1000 characters using RecursiveCharacterTextSplitter.

    # storing the data into the vector database
    yield "Storing data into vector database..."
    vector_store = st.session_state["vector_store"]
    vector_store.reset_collection()
    # created a unique ID for each document using uuid4 and stored it in a list of ids. This will help us to identify each document uniquely in the vector database.
    # Number of unique id = number of chunks in docs
    ids = [str(uuid4()) for _ in range(len(docs))]  # generate unique identifiers for each document using uuid4.
    vector_store.add_documents(docs, ids=ids)  # store the data in the vector database using add_documents method of Chroma class.
    
    yield "Data stored successfully in ChromaDB!"  # return the status of the url processing.
    
# 1. retrieve the data from the chromadb database for query.
# 2. Send Query + chromadb data will be send to llm
# 3. Show the final results

def generate_answer(query):
    # existing code continues here
    vector_store = st.session_state.get("vector_store")
    if vector_store is None:    # checking if the vector database is empty.
        raise RuntimeError("Vector database is Empty")   # raise error if empty
    
    # retrieve the data from the vector database
    retriever = vector_store.as_retriever(search_kwargs={"k": 12})  # retrieve the data from the vector database using as_retriever method of Chroma class. Here we are retrieving the top 12 similar documents for the query.
    docs = retriever.invoke(query)  # get the relevant documents for the query.
    
    # combine all the chunks together
    # .join() method is used to combine all the chunks together into a single string. Here we are joining the page_content of each document in the docs list with two new lines between each chunk.
    # "\n\n" : double new line between each chunk to make the answer more readable.
    # doc.page_content : get the page content of each document in the docs list.
    total_content = "\n\n".join([doc.page_content for doc in docs])
    
    # combine the data and query in a llm prompt.
    prompt = f"""
        You are a helpful document analyzer and assistant.
        Answer the Query in crisp and clear language best fit lines with the most relevant information from the below document.
        I am sharing below Query as well as Document.
        Don't Hallucinate, just give the answer from the shared document.
        If you don't know the answer then simply reply I don't know.
        
        Query: {query}
        
        Document: {total_content}
        
    """
    
    # send the prompt to the llm and get the answer
    response = llm.invoke(prompt)  # send the prompt to the llm and get the answer using invoke method of ChatGroq class.
    return response.content.strip()  # return the answer from the llm.
    
    
    
    
    
    