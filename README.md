# 📄 DocuMine Ultra

**DocuMine Ultra** is an AI-powered PDF intelligence platform built with Streamlit. It allows users to upload one or more PDF documents and instantly extract text, tables, and images, then leverage Google's Gemini AI to summarize, compare, chat with, and analyze document content — all from a single, clean web interface.

---

## ✨ Features

- **📑 Hybrid PDF Extraction** — Layout-aware text extraction using `pdfplumber`, with automatic formatting fixes (e.g. superscripts).
- **🗃️ Table Extraction** — Automatically detects and extracts structured tables from PDFs into clean, downloadable CSV files.
- **🖼️ Image Extraction** — Pulls all embedded images out of uploaded PDFs for preview and download.
- **✍️ Live Document Editor** — Edit extracted text directly in-browser before exporting or analyzing it.
- **🤖 AI Chat with Your Document** — Ask natural-language questions and get answers grounded strictly in the uploaded document content, powered by Google Gemini.
- **📝 AI-Powered Summaries** — Generate brief, standard, or detailed summaries with a single click.
- **⚖️ Document Comparison** — Compare two uploaded documents side-by-side with similarity scoring and an AI-generated breakdown of differences.
- **∑ Formula → LaTeX Converter** — Convert plain-text math expressions into properly formatted LaTeX.
- **🎨 Modern UI** — Clean, neumorphic light-themed interface built entirely with custom CSS on top of Streamlit.

---

## 🛠️ Tech Stack

| Component         | Technology                          |
|--------------------|--------------------------------------|
| Frontend / App     | [Streamlit](https://streamlit.io/)  |
| PDF Text Extraction| `pdfplumber`                        |
| PDF Image/Page Ops | `PyMuPDF` (fitz)                    |
| Data Handling      | `pandas`                            |
| AI Engine          | Google Gemini (`google-generativeai`) |
| PDF Generation     | `reportlab`                         |

---

## 📂 Project Structure

```
DocuMine-Ultra/
│
├── app.py             # Main Streamlit application (UI + logic)
├── extractor.py        # PDF extraction utilities (text, tables, images)
├── requirements.txt    # Python dependencies
├── .env.example         # Template for environment variables
├── .gitignore           # Files/folders excluded from version control
└── README.md            # Project documentation
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/DocuMine-Ultra.git
cd DocuMine-Ultra
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Your API Key

This project uses **Google Gemini** for AI-powered features. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).

Create a `.env` file in the project root (you can copy `.env.example` as a starting point):

```bash
cp .env.example .env
```

Then open `.env` and add your key:

```
GEMINI_API_KEY=your-gemini-api-key-here
```

The app automatically loads this key at runtime via `python-dotenv` — no need to edit `app.py`.

> ⚠️ **Security Note:** The `.env` file is excluded from version control via `.gitignore`. Never commit API keys directly into source code or push them to a public GitHub repository.

### 4. Run the App

```bash
streamlit run app.py
```

The app will open automatically in your default browser at `http://localhost:8501`.

---

## 📋 Requirements

- Python 3.9+
- A valid Google Gemini API key

---

## 🧩 How It Works

1. **Upload** one or more PDF files via the sidebar.
2. Click **Extract & Analyze** to process the documents.
3. Navigate between tabs to:
   - View raw extracted text
   - Edit content live
   - Browse extracted tables and images
   - Chat with the document using AI
   - Generate summaries
   - Compare multiple documents
   - Convert math expressions to LaTeX

---

## 🗺️ Roadmap

- [ ] Multi-language document support
- [ ] OCR support for scanned/image-based PDFs
- [ ] Export AI chat history as PDF
- [ ] User authentication for multi-user deployments

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome. Feel free to open an issue or submit a pull request.

---

## 📄 License

This project is licensed under the MIT License — feel free to use, modify, and distribute it.

---

## 👤 Author

**Hassan Raza**

---

## ⭐ Show Your Support

If you find this project useful, consider giving it a ⭐ on GitHub!
