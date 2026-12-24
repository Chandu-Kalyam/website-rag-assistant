# Website RAG Assistant

A Streamlit app that retrieves relevant content from websites you provide and uses a Groq-hosted language model to answer questions about that content.

## Requirements

- Python 3.10 or later
- A Groq API key

## Setup

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the project dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Add your Groq API key to a `.env` file in the project root:

   ```text
   GROQ_API_KEY=your_groq_api_key
   ```

   Keep this file private; it is excluded from Git.

4. Start the app:

   ```powershell
   streamlit run main.py
   ```

## Usage

Enter up to three website URLs in the sidebar and select **Process URLs**. After processing completes, ask a question in the main page. The app stores the generated Chroma vector database locally in `resources/vectorstore/`; it is not included in this repository.

## Notes

- Website content is fetched when you process the URLs.
- Responses are generated using the configured Groq model and the retrieved website content.
- Your API key and local vector database should not be committed or shared.
