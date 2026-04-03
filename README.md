# AI-System-Design-Generator

AI-System-Design Generator is a tool that converts a simple idea (e.g., “Design a hotel management system”) into a structured system 
design including requirements, architecture, tech stack, APIs, database, and scaling strategy.
It uses a combination of LLM + Vector Database (FAISS) + LangChain pipeline to generate intelligent outputs.

##  How It Works

1. User enters a system idea
2. Relevant context is retrieved from the vector database (FAISS)
3. The system generates:

   * Requirements
   * Architecture
   * Tech Stack
   * Database Design
   * APIs
   * Scaling Strategy
4. Output is returned as structured JSON
5. Generated results are stored back for future improvement

##  Fake LLM vs Real LLM

This project supports two modes:

###  Fake LLM (Default – for Testing)

* No API calls are made
* Returns predefined responses
* Useful for testing UI and pipeline without using tokens

###  Real LLM (Production Mode)

* Uses an actual LLM API
* Generates dynamic and intelligent responses
* Required for real-world usage

##  How to Switch Between Fake and Real LLM

Open your `.env` file and update:

```env
USE_FAKE_LLM=true
```

###  To use Fake LLM (Testing Mode)

```env
USE_FAKE_LLM=true
```

###  To use Real LLM (Production Mode)

```env
USE_FAKE_LLM=false
OPENROUTER_API_KEY=your_api_key
```
The system automatically switches behavior based on this flag

### Start Backend

```bash
uvicorn main:app --reload
```

### Start Frontend

```bash
streamlit run app.py
```


