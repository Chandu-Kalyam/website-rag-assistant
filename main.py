# Project name: website assistant using RAG

# In this project, mention the URL of any website.
# This project will help to answer any question related to taht web link.

import streamlit as st

from rag import process_urls   # importing the process_urls function from rag.py file to process the urls.

from rag import generate_answer  # importing the generate_answer function from rag.py file to generate the answer for the query.

  
st.title("Website Assistant using RAG")

url1 = st.sidebar.text_input("webpagge-1 link")
url2 = st.sidebar.text_input("webpagge-2 link")
url3 = st.sidebar.text_input("webpagge-3 link")

process_url_button = st.sidebar.button("Process URLs")

placeholder = st.empty()  # reserve some space for the page to write the content

# click button start processing the urls
if process_url_button:
    # consider only the url which are not empty and store them in a list. This will help us to process only the valid urls.
    urls = [url.strip() for url in (url1, url2, url3) if url!=""]  # storing urls in a list together.
    
    # process the urls 
    # Here process_urls function is used to process the urls and return the status of each url. 
    for status in process_urls(urls):
        placeholder.text(status)
        
query = placeholder.text_input("Ask a question related to the above urls")

# 1. Based upon question extract the data from the chromadb and then pass it to the LLM model to get the answer.
# 2. Display the answer on the page.
if query:
    answer = generate_answer(query)  # generate_answer function is used to process the query and return the answer and sources.
    
    st.subheader("Answer")
    st.write(answer)  # display the answer on the page.


