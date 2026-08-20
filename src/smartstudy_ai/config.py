import os
from dotenv import load_dotenv

load_dotenv()   

# LLM Provider
# "gemini" (free tier, default) or "azure" 
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")

# Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Azure OpenAI
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

# Chunking
CHUNK_SIZE = 800        
CHUNK_OVERLAP = 150    

# Embedding Model
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Vector Store
VECTOR_DB_DIR = os.path.join(os.path.dirname(__file__), "vector_db")

# Retreival Chunks
TOP_K_CHUNKS = 5

# Database (performance tracker) 
DB_PATH = os.path.join(os.path.dirname(__file__), "database", "smartstudyAI.db")

# Quiz
DEFAULT_QUIZ_LENGTH = 5
