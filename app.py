import streamlit as st
import os
import sys
import json
import streamlit.components.v1 as components
from src.connection import test_neo4j_connection, get_property_graph_store
from src.ingest import ingest_file
from src.query import execute_query
from src.config import init_settings, get_neo4j_credentials

# Page config
st.set_page_config(
    page_title="Context Graph | Neo4j + LlamaIndex",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for high-end SaaS UI styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    
    /* Premium Title Banner */
    .hero-container {
        background: linear-gradient(135deg, #1e1b4b 0%, #311042 50%, #4c1d95 100%);
        border-radius: 16px;
        padding: 35px 25px;
        margin-bottom: 30px;
        border: 1px solid rgba(139, 92, 246, 0.2);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    }
    
    .hero-title {
        color: #ffffff;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0 0 10px 0;
        letter-spacing: -0.025em;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
    }
    
    .hero-subtitle {
        color: #c084fc;
        font-size: 1.1rem;
        font-weight: 400;
        margin: 0;
        opacity: 0.9;
    }
    
    /* Card design */
    .card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    .card-header {
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 12px;
        color: #58a6ff;
        border-bottom: 1px solid #21262d;
        padding-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Connection Badges */
    .badge {
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        display: inline-block;
    }
    
    .badge-success {
        background-color: rgba(35, 134, 54, 0.15);
        color: #56d364;
        border: 1px solid rgba(56, 211, 100, 0.3);
    }
    
    .badge-error {
        background-color: rgba(248, 81, 73, 0.15);
        color: #ff7b72;
        border: 1px solid rgba(248, 81, 73, 0.3);
    }
    
    /* Source list item */
    .source-item {
        background-color: #0d1117;
        border: 1px solid #21262d;
        border-left: 4px solid #8b5cf6;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 15px;
    }
    
    /* Custom button behavior */
    div.stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease-in-out;
        box-shadow: 0 4px 12px rgba(139, 92, 246, 0.2);
    }
    
    div.stButton > button:hover {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(139, 92, 246, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# App Title Banner
st.markdown("""
<div class="hero-container">
    <h1 class="hero-title">Context Graph Intelligence</h1>
    <p class="hero-subtitle">Neo4j + LlamaIndex Property Graph Prototype Boilerplate</p>
</div>
""", unsafe_allow_html=True)

# Initialize settings and check credentials
try:
    init_settings()
except Exception as e:
    st.sidebar.error(f"Error loading config settings: {e}")

creds = get_neo4j_credentials()

# Sidebar: Connection and Ingestion settings
st.sidebar.markdown("### Database Status")

# Check Neo4j Connection status
with st.sidebar:
    connection_ok = False
    try:
        connection_ok = test_neo4j_connection()
    except Exception:
        pass
        
    if connection_ok:
        st.markdown('<span class="badge badge-success">Online & Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge badge-error">Offline / Connection Error</span>', unsafe_allow_html=True)
        
    st.markdown(f"**URI:** `{creds['url']}`")
    st.markdown(f"**Database:** `{creds['database']}`")
    
    st.markdown("---")
    
    # Ingestion wizard
    st.sidebar.markdown("### Graph Ingestion Wizard")
    st.info("Ingest documents to extract nodes and relationships into Neo4j.")
    
    extraction_mode = st.selectbox(
        "Extraction Mode",
        options=["implicit", "simple", "schema"],
        index=0,
        help=("'implicit' (schema-free text pathing), "
              "'simple' (flexible triplets), or "
              "'schema' (strict entity/relation rules).")
    )
    
    # Pre-select option
    use_sample = st.checkbox("Use Sample Context Data", value=True)
    uploaded_file = None
    
    if not use_sample:
        uploaded_file = st.file_uploader("Upload custom TXT or MD document", type=["txt", "md"])
        
    ingest_clicked = st.button("Extract & Index Graph")
    
    if ingest_clicked:
        try:
            with st.spinner("Extracting knowledge graph & vector embeddings..."):
                if use_sample:
                    # locate the sample context file
                    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_context.txt")
                    if not os.path.exists(sample_path):
                        st.error("Sample context file not found! Verify project layout.")
                    else:
                        ingest_file(sample_path, mode=extraction_mode)
                        st.success("Sample context successfully ingested into Neo4j!")
                else:
                    if uploaded_file is None:
                        st.warning("Please upload a file first.")
                    else:
                        # Save uploaded file temporarily in scratch or local folder
                        temp_dir = os.path.join(os.path.dirname(__file__), "temp_uploads")
                        os.makedirs(temp_dir, exist_ok=True)
                        temp_path = os.path.join(temp_dir, uploaded_file.name)
                        with open(temp_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        ingest_file(temp_path, mode=extraction_mode)
                        st.success(f"'{uploaded_file.name}' successfully ingested into Neo4j!")
                        
                        # Clean up temp file
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
        except Exception as e:
            st.error(f"Failed to ingest file: {e}")

# Main Layout Parent Tabs
main_tab_query, main_tab_visualizer = st.tabs([
    "Query Engine", 
    "Graph Database Visualizer"
])

with main_tab_query:
    col_query, col_details = st.columns([2, 1])

    with col_query:
        st.markdown("""
        <div class="card">
            <div class="card-header">Query Context Graph</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Search controls
        search_query = st.text_input(
            "Ask a question to query Neo4j and synthesize an answer:",
            value="Who is Sarah Chen, what projects does she lead, and what tech stack is used?",
            placeholder="Enter your natural language question..."
        )
        
        retriever_mode = st.selectbox(
            "Search Retrieval Mode",
            options=["hybrid", "vector", "synonym", "cypher"],
            index=0,
            help=("'hybrid' (Vector + Synonym search), "
                  "'vector' (Semantic match + path traverse), "
                  "'synonym' (LLM keyword expansion), "
                  "'cypher' (Converts question to raw Cypher query).")
        )
        
        query_clicked = st.button("Run Query")

    with col_details:
        st.markdown("""
        <div class="card">
            <div class="card-header">System Specs</div>
            <p style="margin: 0 0 8px 0; font-size: 0.9rem;"><b>Orchestrator:</b> LlamaIndex PropertyGraphIndex</p>
            <p style="margin: 0 0 8px 0; font-size: 0.9rem;"><b>Graph Engine:</b> Neo4j Property Graph</p>
            <p style="margin: 0 0 8px 0; font-size: 0.9rem;"><b>LLM Base:</b> <code>gpt-4o-mini</code></p>
            <p style="margin: 0; font-size: 0.9rem;"><b>Embeddings:</b> <code>text-embedding-3-small</code></p>
        </div>
        """, unsafe_allow_html=True)

    # Run Query Action
    if query_clicked or search_query:
        if not search_query.strip():
            st.warning("Please enter a valid query string.")
        else:
            try:
                with st.spinner("Retrieving from Neo4j & synthesizing response..."):
                    results = execute_query(search_query, mode=retriever_mode)
                    
                # Create Tabs for neat representation
                tab_ans, tab_paths, tab_cypher, tab_chunks = st.tabs([
                    "Synthesized Answer", 
                    "Retrieved Graph Entities/Paths", 
                    "Generated Cypher", 
                    "Retrieved Source Chunks"
                ])
                
                with tab_ans:
                    st.markdown("### LLM Synthesized Response")
                    st.info(results["response"])
                    
                with tab_paths:
                    st.markdown("### Retrieved Entities & Relationship Metadata")
                    nodes_found = results.get("source_nodes", [])
                    
                    # Check for metadata relationships
                    found_relationships = False
                    for node in nodes_found:
                        meta = node.get("metadata", {})
                        # Look for relationship triplets that may be stored in keys
                        rel_keys = [k for k in meta.keys() if k.startswith("kg_") or "relation" in k.lower()]
                        
                        if rel_keys:
                            found_relationships = True
                            for rk in rel_keys:
                                st.write(f"**From node content related to:** `{node['text'][:60]}...`")
                                st.json(meta[rk])
                                
                    if not found_relationships:
                        st.write("No direct graph triplet keys returned in standard chunk metadata. Review raw metadata in 'Retrieved Source Chunks' tab.")
                        
                with tab_cypher:
                    st.markdown("### Text-To-Cypher Generation")
                    if retriever_mode == "cypher":
                        if results.get("cypher_query"):
                            st.code(results["cypher_query"], language="cypher")
                            if results.get("cypher_response"):
                                st.markdown("#### Database Results:")
                                st.json(results["cypher_response"])
                        else:
                            st.warning("No Cypher query was generated. Make sure your Graph Store schema and credentials are valid.")
                    else:
                        st.info("Cypher queries are only generated under the **cypher** search retrieval mode. Please switch modes and run again to view.")
                        
                with tab_chunks:
                    st.markdown("### Retrieved Text Chunks")
                    if not nodes_found:
                        st.write("No source chunks retrieved.")
                    else:
                        for i, node in enumerate(nodes_found, 1):
                            score = f"(Score: {node['score']:.4f})" if node.get("score") is not None else ""
                            st.markdown(f"""
                            <div class="source-item">
                                <div style="font-weight: 600; color: #8b5cf6; margin-bottom: 5px;">
                                    Chunk #{i} {score} - ID: {node['id']}
                                </div>
                                <div>{node['text']}</div>
                                <details style="margin-top: 10px;">
                                    <summary style="font-size: 0.8rem; cursor: pointer; color: #8a99ad;">View Chunk Metadata</summary>
                                    <pre style="font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; background: #161b22; padding: 10px; border-radius: 4px; overflow-x: auto;">{node['metadata']}</pre>
                                </details>
                            </div>
                            """, unsafe_allow_html=True)
                            
            except Exception as e:
                st.error(f"Query execution failed: {e}")
                import traceback
                st.code(traceback.format_exc(), language="python")

with main_tab_visualizer:
    st.markdown("""
    <div class="card">
        <div class="card-header">Interactive Graph Database Visualizer</div>
        <p style="margin: 0 0 15px 0; font-size: 0.9rem; color: #8a99ad;">
            This visualizer shows a live representation of the nodes and relationships currently stored in your Neo4j database. 
            You can drag nodes, zoom in/out, and hover over relationships to explore details.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if connection_ok:
        try:
            with st.spinner("Loading graph structure from Neo4j..."):
                store = get_property_graph_store()
                # Fetch first 120 relationships
                records = store.structured_query(
                    "MATCH (s)-[r]->(o) "
                    "RETURN s.id AS source, labels(s) AS source_labels, type(r) AS type, o.id AS target, labels(o) AS target_labels "
                    "LIMIT 120"
                )
                
                if not records:
                    st.info("The Neo4j database is currently empty. Use the Ingestion Wizard in the sidebar to populate the graph.")
                else:
                    nodes = {}
                    edges = []
                    
                    for r in records:
                        src = r.get("source")
                        tgt = r.get("target")
                        rel_type = r.get("type")
                        
                        src_labels = r.get("source_labels", [])
                        tgt_labels = r.get("target_labels", [])
                        
                        src_grp = next((l for l in src_labels if l not in ("__Node__", "__Entity__", "Chunk")), "Entity")
                        tgt_grp = next((l for l in tgt_labels if l not in ("__Node__", "__Entity__", "Chunk")), "Entity")
                        
                        src_disp = f"Chunk: {src[:8]}" if "Chunk" in src_labels else src
                        tgt_disp = f"Chunk: {tgt[:8]}" if "Chunk" in tgt_labels else tgt
                        
                        if src not in nodes:
                            nodes[src] = {"id": src, "label": src_disp, "group": src_grp}
                        if tgt not in nodes:
                            nodes[tgt] = {"id": tgt, "label": tgt_disp, "group": tgt_grp}
                            
                        edges.append({"from": src, "to": tgt, "label": rel_type})
                    
                    nodes_json = json.dumps(list(nodes.values()))
                    edges_json = json.dumps(edges)
                    
                    # HTML Vis.js Template
                    html_template = f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
                        <style type="text/css">
                            #mynetwork {{
                                width: 100%;
                                height: 600px;
                                border: 1px solid #30363d;
                                background-color: #0d1117;
                                border-radius: 8px;
                            }}
                        </style>
                    </head>
                    <body>
                    <div id="mynetwork"></div>
                    <script type="text/javascript">
                        var nodes = new vis.DataSet({nodes_json});
                        var edges = new vis.DataSet({edges_json});
                        var container = document.getElementById('mynetwork');
                        var data = {{ nodes: nodes, edges: edges }};
                        var options = {{
                            nodes: {{
                                shape: 'dot',
                                size: 20,
                                font: {{ color: '#ffffff', size: 14, face: 'system-ui' }},
                                borderWidth: 2,
                                shadow: true
                            }},
                            groups: {{
                                PERSON: {{ color: {{ background: '#2563eb', border: '#3b82f6' }} }},
                                ORGANIZATION: {{ color: {{ background: '#059669', border: '#10b981' }} }},
                                PROJECT: {{ color: {{ background: '#d97706', border: '#f59e0b' }} }},
                                TECHNOLOGY: {{ color: {{ background: '#7c3aed', border: '#8b5cf6' }} }},
                                TOPIC: {{ color: {{ background: '#db2777', border: '#ec4899' }} }},
                                ROLE: {{ color: {{ background: '#4b5563', border: '#9ca3af' }} }},
                                EVENT: {{ color: {{ background: '#dc2626', border: '#ef4444' }} }},
                                Chunk: {{ color: {{ background: '#1e293b', border: '#475569' }}, shape: 'box' }},
                                Entity: {{ color: {{ background: '#6b7280', border: '#9ca3af' }} }}
                            }},
                            edges: {{
                                width: 2,
                                font: {{ color: '#8b949e', size: 11, align: 'middle', background: '#0d1117' }},
                                color: {{ color: '#8b5cf6', highlight: '#c084fc', hover: '#a78bfa' }},
                                arrows: {{ to: {{ enabled: true, scaleFactor: 0.5 }} }},
                                smooth: {{ type: 'dynamic' }}
                            }},
                            physics: {{
                                solver: 'forceAtlas2Based',
                                forceAtlas2Based: {{
                                    gravitationalConstant: -100,
                                    centralGravity: 0.01,
                                    springLength: 120,
                                    springConstant: 0.08
                                }}
                            }},
                            interaction: {{ hover: true }}
                        }};
                        var network = new vis.Network(container, data, options);
                    </script>
                    </body>
                    </html>
                    """
                    components.html(html_template, height=620)
        except Exception as e:
            st.error(f"Failed to render graph visualization: {e}")
    else:
        st.warning("Database offline. Please check your credentials in the sidebar to visualize.")
