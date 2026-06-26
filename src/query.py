import sys
from typing import List, Dict, Any, Optional
from llama_index.core import PropertyGraphIndex
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.indices.property_graph import (
    VectorContextRetriever,
    LLMSynonymRetriever,
    TextToCypherRetriever
)
from llama_index.core import Settings
from src.config import init_settings
from src.connection import get_property_graph_store, test_neo4j_connection

def get_sub_retrievers(index: PropertyGraphIndex, mode: str = "hybrid") -> List[Any]:
    """
    Instantiates and returns the list of sub-retrievers based on the selected mode.
    """
    store = index.property_graph_store
    llm = Settings.llm
    embed_model = Settings.embed_model
    
    retrievers = []
    
    if mode in ("vector", "hybrid"):
        # Vector search retrieves nodes by vector similarity and traverses local paths
        try:
            vector_retriever = VectorContextRetriever(
                store,
                embed_model=embed_model,
                similarity_top_k=3
            )
            retrievers.append(vector_retriever)
        except Exception as e:
            print(f"Warning: Could not initialize VectorContextRetriever: {e}", file=sys.stderr)
            
    if mode in ("synonym", "hybrid"):
        # Synonym retriever uses the LLM to expand query words to matching graph nodes
        synonym_retriever = LLMSynonymRetriever(
            store,
            llm=llm
        )
        retrievers.append(synonym_retriever)
        
    if mode == "cypher":
        # Text-to-Cypher translator
        cypher_retriever = TextToCypherRetriever(
            store,
            llm=llm,
            include_raw_response_as_metadata=True
        )
        retrievers.append(cypher_retriever)
        
    # Default fallback to Vector + Synonym if none initialized
    if not retrievers:
        print("Fallback: Using default hybrid retrievers.", file=sys.stderr)
        retrievers = [
            VectorContextRetriever(store, embed_model=embed_model, similarity_top_k=2),
            LLMSynonymRetriever(store, llm=llm)
        ]
        
    return retrievers

def execute_query(query_str: str, mode: str = "hybrid") -> Dict[str, Any]:
    """
    Executes a natural language query against the Neo4j PropertyGraphIndex.
    
    Args:
        query_str (str): The search query.
        mode (str): The retriever mode ('vector', 'synonym', 'cypher', 'hybrid').
        
    Returns:
        Dict[str, Any]: Formatted query response, including the natural language 
                        answer, retrieved source nodes, and metadata paths.
    """
    # 1. Initialize global settings
    init_settings()
    
    # 2. Check connection to Neo4j
    if not test_neo4j_connection():
        raise ConnectionError("Could not connect to Neo4j database.")
        
    # 3. Initialize the property graph store and the index
    graph_store = get_property_graph_store()
    index = PropertyGraphIndex.from_existing(
        property_graph_store=graph_store
    )
    
    # 4. Configure retriever
    sub_retrievers = get_sub_retrievers(index, mode=mode)
    retriever = index.as_retriever(
        sub_retrievers=sub_retrievers,
        include_text=True
    )
    
    # 5. Fetch raw matching nodes
    retrieved_nodes = retriever.retrieve(query_str)
    
    # 6. Execute standard Q&A synthesis
    query_engine = RetrieverQueryEngine.from_args(
        retriever=retriever,
        llm=Settings.llm
    )
    response = query_engine.query(query_str)
    
    # 7. Format output details
    formatted_nodes = []
    cypher_query_found: Optional[str] = None
    cypher_response_found: Optional[str] = None
    
    for node_with_score in retrieved_nodes:
        node = node_with_score.node
        score = getattr(node_with_score, "score", None)
        
        # Check if cypher query details are in metadata (TextToCypherRetriever specific)
        if "cypher_query" in node.metadata:
            cypher_query_found = node.metadata["cypher_query"]
        if "raw_response" in node.metadata:
            cypher_response_found = node.metadata["raw_response"]
            
        formatted_nodes.append({
            "id": node.node_id,
            "text": node.text,
            "score": score,
            "metadata": node.metadata
        })
        
    return {
        "query": query_str,
        "mode": mode,
        "response": str(response),
        "source_nodes": formatted_nodes,
        "cypher_query": cypher_query_found,
        "cypher_response": cypher_response_found
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/query.py <query_text> [mode]")
        sys.exit(1)
        
    q = sys.argv[1]
    m = sys.argv[2] if len(sys.argv) > 2 else "hybrid"
    
    res = execute_query(q, mode=m)
    print("\n--- QUERY ---")
    print(res["query"])
    print(f"\n--- MODE: {res['mode'].upper()} ---")
    print("\n--- RESPONSE ---")
    print(res["response"])
    if res["cypher_query"]:
        print("\n--- GENERATED CYPHER ---")
        print(res["cypher_query"])
    print("\n--- RETRIEVED SOURCES ---")
    for idx, node in enumerate(res["source_nodes"], 1):
        print(f"\nSource {idx} (ID: {node['id']}, Score: {node['score']}):")
        print(f"Content: {node['text'][:200]}...")
