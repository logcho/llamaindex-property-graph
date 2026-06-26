import os
import sys
from dotenv import load_dotenv
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.core import Settings

# Load environment variables from .env
load_dotenv()

def init_settings():
    """
    Initialize global LlamaIndex settings such as the default LLM and Embedding models.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("WARNING: OPENAI_API_KEY is not set in the environment or .env file.", file=sys.stderr)
        print("Please check your environment settings. LlamaIndex queries/extraction may fail.", file=sys.stderr)
    
    # Configure default LLM
    llm_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    Settings.llm = OpenAI(
        model=llm_model,
        api_key=api_key
    )
    
    # Configure default Embedding Model
    embed_model_name = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    Settings.embed_model = OpenAIEmbedding(
        model=embed_model_name,
        api_key=api_key
    )

def get_neo4j_credentials():
    """
    Retrieve Neo4j credentials from environment variables.
    """
    return {
        "url": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        "username": os.getenv("NEO4J_USERNAME", "neo4j"),
        "password": os.getenv("NEO4J_PASSWORD", "password"),
        "database": os.getenv("NEO4J_DATABASE", "neo4j")
    }
