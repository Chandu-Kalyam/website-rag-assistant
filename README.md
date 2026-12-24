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

## Deploy on Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with the GitHub account that owns this repository.
2. Select **Create app**, then choose `Chandu-Kalyam/website-rag-assistant`, the `main` branch, and `main.py`.
3. In the app's **Advanced settings** or **Settings > Secrets**, add your Groq key as TOML:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

   Enter the real key directly in Streamlit's Secrets interface. Never commit it or paste it into a public file.
4. Keep Streamlit Community Cloud's default Python version unless you have a specific compatibility reason to change it, then deploy.

The app also supports a local `.env` file as described above. Streamlit Cloud secrets are read directly by the app.

## Usage

Enter up to three website URLs in the sidebar and select **Process URLs**. After processing completes, ask a question in the main page. Each browser session gets its own generated Chroma database under `resources/vectorstore/`, which is not included in this repository. Streamlit Community Cloud's local filesystem is temporary, so reprocess your URLs after an app restart.

## Notes

- Website content is fetched when you process the URLs.
- Responses are generated using the configured Groq model and the retrieved website content.
- Your API key and local vector database should not be committed or shared.
- Each new URL processing run replaces the current browser session's indexed websites.
