# RAG Community Matchmaker 🚀

A beginner-friendly, production-ready, full-stack AI platform designed to match university students into project and hackathon teams. Using **Retrieval-Augmented Generation (RAG)**, semantic embeddings, and Large Language Models, the platform identifies compatible teammates and explains the rationale behind the recommendations.

---

## 📖 Project Overview

When students form teams for hackathons, capstones, or projects, they often struggle to find partners with complementary skills and shared interests. The **RAG Community Matchmaker** solves this by:
1. Allowing students to register their details (skills, bio, interests, experience, and GitHub).
2. Generating 384-dimensional dense vector embeddings of their profiles using Sentence Transformers.
3. Indexing these vectors in **Pinecone** for high-speed semantic similarity retrieval.
4. Using **LangChain** to orchestrate the RAG pipeline, retrieving the top matching candidates and sending them to **Groq (Llama 3)** to generate a contextual explanation of why the selected profiles make a good fit.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI, Uvicorn, SQLite (local database persistence)
- **Frontend**: Streamlit, Custom HTML/CSS/JS Injection (premium dark glassmorphism theme)
- **Orchestration**: LangChain, Pydantic (data validation)
- **Vector Database**: Pinecone
- **Embeddings Model**: Sentence Transformers (`all-MiniLM-L6-v2` - 384 dimensions)
- **LLM Provider**: Groq API (Llama 3 model `llama3-8b-8192`)
- **Containerization**: Docker

---

## 📐 System Architecture

The following diagram illustrates how data flows between the user, frontend, backend API, SQLite metadata store, Pinecone vector search, and Groq LLM:

```mermaid
flowchart TD
    User([User]) <-->|Interacts| Frontend[Streamlit Frontend]
    Frontend <-->|REST API| Backend[FastAPI Backend]
    
    subgraph Data Layer
        Backend <-->|CRUD Profiles| SQLite[(SQLite DB)]
        Backend -->|all-MiniLM-L6-v2| Embedding[Embeddings Manager]
        Backend -->|Upsert/Query Vectors| Pinecone[(Pinecone Vector DB)]
    end
    
    subgraph RAG Pipeline
        Backend <-->|Retrieves Top Matches| Pinecone
        Backend -->|Context + Query| LangChain[LangChain Prompt Template]
        LangChain -->|Llama 3 Query| Groq[Groq API LLM]
        Groq -->|Match Justification| LangChain
        LangChain -->|Return Response| Backend
    end
```

---

## 🚀 Getting Started (Local Installation)

The project includes an automatic local fallback mechanism. **You can launch and test the entire project immediately without Pinecone or Groq API keys**; the backend will perform local keyword matching and return informative warnings rather than crashing!

### 1. Prerequisites
- Python 3.11+
- Git

### 2. Clone the Repository
```bash
git clone https://github.com/your-username/RAG-Community-Matchmaker.git
cd RAG-Community-Matchmaker
```

### 3. Set Up Environment Variables
Navigate to the `backend/` directory and copy the `.env.example` file to `.env`:
```bash
cd backend
cp .env.example .env
```
Open `.env` and fill in your API credentials:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
PINECONE_API_KEY=pcsk_your_pinecone_api_key_here
PINECONE_INDEX_NAME=rag-community-matchmaker
PINECONE_ENVIRONMENT=us-east-1
```

### 4. Running the Backend
Create a virtual environment and install backend dependencies:
```bash
# From RAG-Community-Matchmaker/ directory
python -m venv venv
source venv/Scripts/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```
Start the FastAPI server:
```bash
python backend/run.py
```
The backend starts on `http://localhost:8000`. You should see logs confirming SQLite database seeding with sample profiles.

### 5. Running the Frontend
Open a new terminal window, activate the virtual environment, and install frontend dependencies:
```bash
# From RAG-Community-Matchmaker/ directory
source venv/Scripts/activate  # On Windows: venv\Scripts\activate
pip install -r frontend/requirements.txt
```
Start the Streamlit dashboard:
```bash
streamlit run frontend/app.py
```
The dashboard opens automatically in your browser at `http://localhost:8501`.

---

## 🐳 Running with Docker

You can package and run the entire application as a single Docker container:

1. **Build the Docker Image**:
   ```bash
   docker build -t rag-matchmaker .
   ```

2. **Run the Container**:
   Make sure to pass your API keys as environment variables:
   ```bash
   docker run -p 8000:8000 -p 8501:8501 \
     -e GROQ_API_KEY="your_groq_api_key" \
     -e PINECONE_API_KEY="your_pinecone_api_key" \
     rag-matchmaker
   ```

---

## 🔌 API Documentation

FastAPI automatically generates interactive Swagger docs at `http://localhost:8000/docs`.

| Endpoint | Method | Description | Payload Example |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | API root and active configuration status. | None |
| `/health` | `GET` | Database & Pinecone connectivity status. | None |
| `/users` | `GET` | List all registered student profiles. | None |
| `/register` | `POST` | Registers a student and indexes them in Pinecone. | See User Registration schema below |
| `/match` | `POST` | Searches for teammates and runs RAG analysis. | See Match Request schema below |

### User Registration (`POST /register`)
```json
{
  "name": "Sarah Jenkins",
  "college": "Stanford University",
  "skills": ["Python", "FastAPI", "React"],
  "interests": ["Generative AI", "Web3"],
  "experience": "Developed a decentralized voting app during Stanford Hackathon.",
  "github": "https://github.com/sarah-j",
  "bio": "CS sophomore interested in RAG and decentralized tech."
}
```

### Match Request (`POST /match`)
```json
{
  "skills": ["React", "CSS"],
  "interests": ["UI/UX Design"],
  "limit": 3
}
```

---

## 📸 Interface Preview (Screenshots)

*The frontend features a dark glassmorphic layout, using custom fonts and gradient accents:*

1. **Find Teammates Tab**:
   Input match criteria and select skills to trigger the LangChain prompt template. Llama 3 parses the candidate details and outputs a detailed compatibility breakdown.
2. **Community Registry Tab**:
   Displays cards containing user bio, college, and custom styled badges for skills and interests.
3. **Register Tab**:
   A streamlined entry form with validation rules preventing blank values or invalid GitHub links.

---

## 🚀 Future Improvements

- **Filter by College**: Allow searching for teammates within the same university.
- **GitHub Sync**: Fetch repository languages and commit metadata dynamically from the GitHub API using users' profiles.
- **Direct Messaging**: Integrate a chat system (e.g., using WebSockets) to let matched students communicate instantly.
- **Advanced Matchmaking Filtering**: Support hard filters (e.g., must know a specific language) combined with semantic search.

---

## 💼 Resume Bullet Points (For Students & Developers)

Adding this project to your resume? Here are impact-driven bullet points you can use:

- *Designed and deployed a full-stack Retrieval-Augmented Generation (RAG) platform using **FastAPI** and **Streamlit**, matching university students into project teams based on semantic profile similarity.*
- *Implemented a hybrid database architecture pairing **SQLite** for low-latency relational metadata storage and **Pinecone Vector Database** for efficient cosine similarity queries over 384-dimensional embeddings generated by **Sentence Transformers**.*
- *Orchestrated a conversational RAG pipeline using **LangChain** and **Groq (Llama 3)**, reducing teammate discovery time by translating unstructured search requirements into contextual partner justifications.*
- *Engineered a robust backend featuring decoupled modular services, complete Pydantic data validation, and graceful local fallbacks that allow server operations during cloud API outages.*
