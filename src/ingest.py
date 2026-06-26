import os
import sys
from llama_index.core import SimpleDirectoryReader, PropertyGraphIndex
from src.config import init_settings
from src.connection import get_property_graph_store, test_neo4j_connection
from src.extractor import get_extractors

def ingest_file(file_path: str, mode: str = "implicit") -> PropertyGraphIndex:
    """
    Reads a file from file_path, extracts graph entities and relationships, 
    and inserts them into the Neo4j property graph.
    
    Args:
        file_path (str): Path to the text or markdown file to ingest.
        mode (str): Extraction mode ('implicit', 'simple', 'schema').
        
    Returns:
        PropertyGraphIndex: The instantiated property graph index.
    """
    # 1. Initialize global settings (LLM and embedding models)
    init_settings()
    
    # 2. Check connection to Neo4j
    if not test_neo4j_connection():
        print("CRITICAL: Neo4j connection verification failed. Ingestion aborted.", file=sys.stderr)
        raise ConnectionError("Could not connect to Neo4j database.")
        
    if not os.path.exists(file_path):
        print(f"CRITICAL: Input file not found at {file_path}", file=sys.stderr)
        raise FileNotFoundError(f"Input file not found: {file_path}")
        
    print(f"Reading input file: {file_path}")
    
    # 3. Load documents using SimpleDirectoryReader
    reader = SimpleDirectoryReader(input_files=[file_path])
    documents = reader.load_data()
    print(f"Loaded {len(documents)} document chunk(s).")
    
    # 4. Initialize the Neo4j Graph Store
    graph_store = get_property_graph_store()
    
    # 5. Retrieve selected extractors
    kg_extractors = get_extractors(mode=mode)
    
    # 6. Build the PropertyGraphIndex
    print(f"Starting extraction and ingestion into Neo4j using '{mode}' mode...")
    index = PropertyGraphIndex.from_documents(
        documents,
        property_graph_store=graph_store,
        kg_extractors=kg_extractors,
        show_progress=True
    )
    
    print("Ingestion complete. Nodes and relationships successfully written to Neo4j.")
    return index

if __name__ == "__main__":
    # Test script ingestion on the sample context
    sample_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_context.txt")
    if os.path.exists(sample_file):
        ingest_file(sample_file, mode="schema")
    else:
        print(f"Sample file not found at {sample_file}")
