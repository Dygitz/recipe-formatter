# Recipe Formatter

A Flask web application that takes a recipe PDF and an image, extracts the content using Grok (LLM), and generates a beautifully formatted PDF.

## Setup

1.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    ```

2.  **Activate the virtual environment:**
    - Windows: `venv\Scripts\activate`
    - Mac/Linux: `source venv/bin/activate`

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set Environment Variables:**
    You need a Grok API key. You can set it in a `.env` file or in your terminal session.
    
    **Option A: .env file (Recommended)**
    Create a file named `.env` in the root directory:
    ```
    GROQ_API_KEY=your_grok_api_key_here
    SECRET_KEY=your_secret_key_here
    ```

    **Option B: Terminal**
    - Windows (PowerShell): `$env:GROQ_API_KEY="your_key"`
    - Mac/Linux: `export GROQ_API_KEY="your_key"`

## Running the Server

```bash
python app.py
```

Access the application at `http://127.0.0.1:5000`.
