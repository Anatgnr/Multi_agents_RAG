"""
StackEasy RAG Web Interface - Streamlit App

Multi-page interface for:
1. Document Upload & Ingestion
2. Chat with RAG
3. Vector Database Statistics
"""

import os
import sys
import streamlit as st
from pathlib import Path
import tempfile
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from crewai_integration.crew import get_hierarchical_crew
from vectorStore.weaviat_client import WeaviateClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =====================================================================
# PAGE CONFIGURATION
# =====================================================================

st.set_page_config(
    page_title="StackEasy RAG",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 18px;
        font-weight: bold;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================================
# SESSION STATE INITIALIZATION
# =====================================================================

if "crew" not in st.session_state:
    st.session_state.crew = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "weaviate_client" not in st.session_state:
    st.session_state.weaviate_client = WeaviateClient()

# =====================================================================
# HELPER FUNCTIONS
# =====================================================================

def get_crew():
    """Get or create crew instance."""
    if st.session_state.crew is None:
        with st.spinner("🚀 Initializing CrewAI..."):
            st.session_state.crew = get_hierarchical_crew(verbose=False)
    return st.session_state.crew

def format_file_size(size_bytes):
    """Format bytes to human readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"

# =====================================================================
# HEADER
# =====================================================================

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.title("🚀 StackEasy RAG")
    st.markdown("**Multi-Agent Retrieval-Augmented Generation**")

st.divider()

# =====================================================================
# TABS
# =====================================================================

tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload Documents", "💬 Chat", "📚 Documents", "📊 Statistics"])

# =====================================================================
# TAB 1: UPLOAD DOCUMENTS
# =====================================================================

with tab1:
    st.header("📤 Document Ingestion")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        Upload documents to ingest into the RAG system. Supported formats:
        - 📄 **PDF** - Portable Document Format
        - 📘 **DOCX** - Microsoft Word
        - 📝 **TXT** - Plain text
        - 📋 **MD** - Markdown
        """)
    
    with col2:
        reset_before_ingest = st.checkbox(
            "Reset vector database before ingestion",
            value=False,
            help="Clear Weaviate before processing new documents"
        )
    
    st.divider()
    
    # Advanced options
    with st.expander("⚙️ Advanced Options"):
        col1, col2 = st.columns(2)
        with col1:
            chunk_size = st.slider(
                "Chunk size (words)",
                min_value=100,
                max_value=1000,
                value=300,
                step=50
            )
        with col2:
            overlap = st.slider(
                "Chunk overlap (words)",
                min_value=0,
                max_value=200,
                value=50,
                step=10
            )
    
    st.divider()
    
    # File upload
    uploaded_files = st.file_uploader(
        "Drop files here or click to select",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        st.markdown(f"### Selected Files ({len(uploaded_files)})")
        
        total_size = 0
        for file in uploaded_files:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"📄 {file.name}")
            with col2:
                st.caption(f"Size: {format_file_size(file.size)}")
                total_size += file.size
            with col3:
                st.caption(f"Type: {file.type}")
        
        st.caption(f"**Total size**: {format_file_size(total_size)}")
        
        st.divider()
        
        # Process button
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col2:
            process_button = st.button(
                "🚀 Ingest Documents",
                use_container_width=True,
                type="primary"
            )
        
        if process_button:
            st.session_state.ingestion_results = []
            
            with st.spinner("📥 Processing documents..."):
                crew = get_crew()
                
                for uploaded_file in uploaded_files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp:
                        tmp.write(uploaded_file.getbuffer())
                        tmp_path = tmp.name
                    
                    try:
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        status_text.text(f"⏳ Processing {uploaded_file.name}...")
                        progress_bar.progress(50)
                        
                        # Ingest via crew
                        result = crew.ingest_document(
                            file_path=tmp_path,
                            chunk_size=chunk_size,
                            overlap=overlap,
                            reset=reset_before_ingest and uploaded_files.index(uploaded_file) == 0
                        )
                        
                        progress_bar.progress(100)
                        st.session_state.ingestion_results.append({
                            "filename": uploaded_file.name,
                            "success": result.get("success", False),
                            "result": result
                        })
                        
                        # Cleanup
                        os.unlink(tmp_path)
                        
                    except Exception as e:
                        logger.error(f"Error processing {uploaded_file.name}: {e}")
                        st.session_state.ingestion_results.append({
                            "filename": uploaded_file.name,
                            "success": False,
                            "error": str(e)
                        })
            
            # Display results
            st.divider()
            st.markdown("### 📋 Ingestion Results")
            
            success_count = sum(1 for r in st.session_state.ingestion_results if r["success"])
            total_count = len(st.session_state.ingestion_results)
            
            # Summary
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Files", total_count)
            with col2:
                st.metric("Successful", success_count, f"+{success_count}")
            with col3:
                st.metric("Failed", total_count - success_count, f"{total_count - success_count}")
            with col4:
                st.metric("Success Rate", f"{success_count/total_count*100:.0f}%")
            
            st.divider()
            
            # Detailed results
            for result in st.session_state.ingestion_results:
                if result["success"]:
                    st.markdown(f"✅ **{result['filename']}** - Processed successfully")
                else:
                    st.markdown(f"❌ **{result['filename']}** - Failed")
                    if "error" in result:
                        st.error(result["error"])
            
            # Refresh app to update stats in other tabs
            st.divider()
            if success_count > 0:
                st.success(f"✅ Successfully ingested {success_count} document(s)!")
                st.info("💡 Switch to the **📚 Documents** or **📊 Statistics** tab to see your ingested documents.")
                import time
                time.sleep(1)
                st.rerun()

# =====================================================================
# TAB 2: CHAT
# =====================================================================

with tab2:
    st.header("💬 Chat with Your Documents")
    
    # System info
    col1, col2 = st.columns(2)
    with col1:
        try:
            chunk_count = st.session_state.weaviate_client.count_chunks()
            st.info(f"📊 {chunk_count} chunks in vector database")
        except:
            st.warning("Vector database not available")
    
    with col2:
        if st.button("🔄 Refresh stats"):
            st.rerun()
    
    st.divider()
    
    # Chat interface
    col1, col2 = st.columns([1, 5])
    with col2:
        top_k = st.slider(
            "Documents to retrieve (top-k)",
            min_value=1,
            max_value=20,
            value=5,
            help="Number of relevant documents to retrieve"
        )
    
    st.divider()
    
    # Chat messages
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"], avatar="👤" if message["role"] == "user" else "🤖"):
                st.markdown(message["content"])
    
    # Input
    st.divider()
    
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Ask a question about your documents...",
            placeholder="What would you like to know?",
            label_visibility="collapsed"
        )
    with col2:
        send_button = st.button("📤 Send", use_container_width=True, type="primary")
    
    # Process query
    if send_button and user_input:
        # Add user message
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get response
        with st.spinner("🤔 Thinking..."):
            crew = get_crew()
            result = crew.answer_question(
                query=user_input,
                top_k=top_k
            )
        
        # Add assistant message
        if result.get("success"):
            response = result.get("result", "No response generated")
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })
        else:
            error_msg = result.get("error", "Unknown error occurred")
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": f"❌ Error: {error_msg}"
            })
        
        st.rerun()

# =====================================================================
# TAB 3: DOCUMENTS BROWSER
# =====================================================================

with tab3:
    st.header("📚 Stored Documents")
    
    try:
        client = st.session_state.weaviate_client
        
        # Get all documents grouped by source
        chunks_by_source = client.get_chunks_by_source()
        
        if not chunks_by_source:
            st.info("📭 No documents in the database yet. Upload documents in the first tab!")
        else:
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                total_chunks = sum(len(chunks) for chunks in chunks_by_source.values())
                st.metric("Total Chunks", total_chunks)
            
            with col2:
                st.metric("Total Sources", len(chunks_by_source))
            
            with col3:
                st.metric("Avg Chunks/Source", f"{total_chunks / len(chunks_by_source):.1f}")
            
            st.divider()
            
            # Display documents by source
            st.markdown("### Documents by Source")
            
            for source in sorted(chunks_by_source.keys()):
                chunks = chunks_by_source[source]
                
                with st.expander(f"📄 {source} ({len(chunks)} chunks)", expanded=False):
                    # Source info
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.write(f"**Chunks**: {len(chunks)}")
                    with col2:
                        total_chars = sum(len(chunk["text"]) for chunk in chunks)
                        st.write(f"**Total chars**: {total_chars:,}")
                    with col3:
                        first_chunk = chunks[0]
                        st.write(f"**First page**: {first_chunk.get('page', 'N/A')}")
                    
                    # Display each chunk
                    for i, chunk in enumerate(chunks):
                        chunk_col1, chunk_col2 = st.columns([1, 4])
                        
                        with chunk_col1:
                            st.caption(f"Chunk #{i+1} (idx: {chunk.get('chunk_index', i)})")
                        
                        with chunk_col2:
                            if chunk.get('page'):
                                st.caption(f"📖 Page {chunk['page']}")
                        
                        # Chunk text
                        with st.container(border=True):
                            st.write(chunk["text"][:500] + ("..." if len(chunk["text"]) > 500 else ""))
                            
                            # Metadata
                            meta_col1, meta_col2, meta_col3 = st.columns(3)
                            with meta_col1:
                                st.caption(f"🔑 ID: {chunk.get('chunk_id', 'N/A')[:12]}...")
                            with meta_col2:
                                tokens = (chunk.get('end_token', 0) or 0) - (chunk.get('start_token', 0) or 0)
                                st.caption(f"📊 Tokens: {tokens if tokens > 0 else 'N/A'}")
                            with meta_col3:
                                st.caption(f"🆔 UUID: {str(chunk.get('uuid', 'N/A'))[:12]}...")
    
    except Exception as e:
        st.error(f"Error loading documents: {e}")

# =====================================================================
# TAB 4: STATISTICS
# =====================================================================

with tab4:
    st.header("📊 Vector Database Statistics")
    
    try:
        client = st.session_state.weaviate_client
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            chunk_count = client.count_chunks()
            st.metric("Total Chunks", chunk_count)
        
        with col2:
            st.metric("Embedding Dimension", "768")
        
        with col3:
            st.metric("Vector DB", "Weaviate v1.34.2")
        
        st.divider()
        
        st.markdown("### Database Information")
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.write("**Collection**: DocumentChunk")
            st.write("**Properties**: 7")
            st.write("  • text")
            st.write("  • source")
            st.write("  • page")
            st.write("  • chunk_id")
            st.write("  • chunk_index")
            st.write("  • start_token")
            st.write("  • end_token")
        
        with info_col2:
            st.write("**Embedding Model**: nomic-embed-text")
            st.write("**Index Type**: HNSW")
            st.write("**Vector Size**: 768 dimensions")
            st.write("**Storage**: Local Weaviate")
        
        st.divider()
        
        # Reset option
        st.markdown("### ⚠️ Danger Zone")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write("Clear all chunks from the vector database")
        with col2:
            if st.button("🗑️ Reset Database", type="secondary"):
                with st.spinner("Resetting database..."):
                    client.reset()
                    st.success("✅ Database cleared successfully")
                    st.rerun()
    
    except Exception as e:
        st.error(f"Error connecting to vector database: {e}")

# =====================================================================
# FOOTER
# =====================================================================

st.divider()
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    ---
    **StackEasy RAG** v0.2 | Multi-Agent RAG System
    
    Built with CrewAI, Weaviate & Ollama
    """)
    st.caption("🚀 Powered by CrewAI • 🗄️ Weaviate • 🦙 Ollama")
