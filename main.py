import argparse
import sys
import os
from src.connection import test_neo4j_connection
from src.ingest import ingest_file
from src.query import execute_query

def main():
    parser = argparse.ArgumentParser(
        description="Neo4j + LlamaIndex Property Graph Boilerplate Command Line Interface."
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Command: check-connection
    subparsers.add_parser(
        "check-connection",
        help="Validate credentials and test connectivity to the Neo4j instance."
    )

    # Command: ingest
    ingest_parser = subparsers.add_parser(
        "ingest",
        help="Ingest a text/markdown file to extract relationships and nodes, loading them into Neo4j."
    )
    ingest_parser.add_argument(
        "--file", 
        type=str, 
        default="data/sample_context.txt",
        help="Path to the document file to ingest (default: data/sample_context.txt)."
    )
    ingest_parser.add_argument(
        "--mode", 
        type=str, 
        choices=["implicit", "simple", "schema"], 
        default="implicit",
        help="Extraction mode to use (default: implicit)."
    )

    # Command: query
    query_parser = subparsers.add_parser(
        "query",
        help="Query the property graph database."
    )
    query_parser.add_argument(
        "query_text", 
        type=str,
        help="The query or question to ask the context graph."
    )
    query_parser.add_argument(
        "--mode", 
        type=str, 
        choices=["vector", "synonym", "cypher", "hybrid"], 
        default="hybrid",
        help="Retrieval search strategy to use (default: hybrid)."
    )

    args = parser.parse_parser = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        if args.command == "check-connection":
            success = test_neo4j_connection()
            sys.exit(0 if success else 1)

        elif args.command == "ingest":
            print(f"Initializing ingestion for: {args.file}")
            print(f"   Extraction mode: {args.mode}")
            
            # Resolve relative paths
            file_path = args.file
            if not os.path.isabs(file_path):
                file_path = os.path.abspath(file_path)
                
            ingest_file(file_path, mode=args.mode)
            print("Ingestion complete.")
            
        elif args.command == "query":
            print(f"Searching: '{args.query_text}' using mode: {args.mode}")
            result = execute_query(args.query_text, mode=args.mode)
            
            print("\n" + "="*40)
            print("ANSWER:")
            print("="*40)
            print(result["response"])
            print("="*40)
            
            if result.get("cypher_query"):
                print("\nGENERATED CYPHER QUERY:")
                print("-"*40)
                print(result["cypher_query"])
                print("-"*40)
                
            print(f"\nRETRIEVED SOURCE NODES: {len(result['source_nodes'])}")
            for idx, node in enumerate(result["source_nodes"], 1):
                score_str = f"Score: {node['score']:.4f}" if node.get('score') is not None else "N/A"
                print(f"\n[{idx}] Node ID: {node['id']} ({score_str})")
                print(f"    Excerpt: {node['text'][:150]}...")
                # If there are relations in metadata, display them
                meta = node["metadata"]
                if "relations" in meta or any(k.startswith("kg_") for k in meta.keys()):
                    print(f"    Graph Metadata Keys: {[k for k in meta.keys() if k != 'file_path']}")
            print("="*40)

    except Exception as e:
        print(f"\nError during command execution: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
