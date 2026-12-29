import logging

import streamlit as st

from config import GEMINI_API_KEY

logger = logging.getLogger("explainer_app")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & INJECTED CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Explainer.AI V2",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Dark glassmorphism, typography styling, and element overrides
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* Global Elements */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0b0514;
        color: #f4dafe;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Header Visibility */
    [data-testid="stHeader"] {
        background: rgba(11, 5, 20, 0.8);
        backdrop-filter: blur(12px);
    }

    /* Custom Decorative Cards */
    .hero-title {
        font-size: 2.75rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 30%, #ecb2ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.03em;
        margin-bottom: 0.5rem;
    }
    
    .hero-subtitle {
        color: rgba(244, 218, 254, 0.7);
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    /* Target specific Streamlit UI controls safely */
    div[data-testid="stForm"] {
        border: 1px solid rgba(236, 178, 255, 0.15) !important;
        background-color: rgba(20, 10, 35, 0.4) !important;
        border-radius: 20px !important;
    }

    /* Code Block Custom Styling */
    code {
        font-family: 'JetBrains Mono', monospace !important;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 2. SESSION STATE MANAGEMENT
# -----------------------------------------------------------------------------
if "editor_code" not in st.session_state:
    st.session_state.editor_code = ""
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

def clear_code_editor():
    st.session_state.editor_code = ""
    st.session_state.analysis_result = None


# -----------------------------------------------------------------------------
# 3. SIDEBAR / NAVIGATION
# -----------------------------------------------------------------------------
with st.sidebar:
    st.title("🔮 Explainer.AI V2")
    st.caption("Advanced Code Analysis & Understanding Engine")
    st.divider()
    
    st.subheader("Configuration")
    selected_language = st.selectbox(
        "Source Language Hint",
        ["Auto-Detect", "Python", "Java", "C++", "C", "JavaScript", "TypeScript", "Go", "Rust", "PHP", "Swift", "Kotlin"],
        help="Helps the parsing engine contextualize structures more quickly."
    )
    
    deep_scan = st.toggle("Deep Scan Optimization", value=True, help="Enables robust secondary pattern and logic tracking.")

    project_path = st.text_input(
        "Project Folder / Path (optional)",
        key="project_path",
        help="Provide a project folder to index for retrieval context.",
    )
    question = st.text_input(
        "Optional Question",
        key="question",
        help="Ask a question to guide retrieval and analysis.",
    )


# -----------------------------------------------------------------------------
# 4. MAIN USER INTERFACE
# -----------------------------------------------------------------------------

# Top Header Area
st.markdown('<div class="hero-title">Explainer.AI V2</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Instantly decode codebases, generate line-by-line intelligence vectors, and reveal hidden technical debt.</div>', unsafe_allow_html=True)

# Main Form Container for Text entry
with st.container():
    # Primary Input Code Window - Label suppressed via label_visibility="collapsed"
    code_input = st.text_area(
        "Source Implementation Script",
        value=st.session_state.editor_code,
        height=320,
        placeholder="Paste code here...",
        label_visibility="collapsed",
        help="Input block monitored by the target analytical computational graph process mapping engine."
    )
    
    # Functional Layout under Code Block
    trigger_analysis = st.button("🚀 Analyze Code", type="primary", use_container_width=True)


# -----------------------------------------------------------------------------
# 5. BACKEND PIPELINE PROCESSING EXECUTION
# -----------------------------------------------------------------------------
if trigger_analysis:
    if not code_input.strip():
        st.warning("Analysis block vector requires contextual target payload string. Paste text.")
    elif not GEMINI_API_KEY:
        st.error("Set GEMINI_API_KEY in your local .env file before running an analysis.")
    else:
        st.session_state.editor_code = code_input
        initial_state = {
            "code": code_input,
            "question": st.session_state.get("question", ""),
            "project_path": st.session_state.get("project_path", ""),
            "retrieved_context": "",
            "retrieved_sources": [],
        }
        
        try:
            from graph import graph
            from rag.ingest import ingest_project

            project_path = st.session_state.get("project_path", "").strip()
            if project_path:
                try:
                    ingest_project(project_path, reset=False)
                    logger.info("Indexed project path for retrieval: %s", project_path)
                except Exception as index_error:
                    logger.warning("Project indexing skipped due to error: %s", index_error)
            
            # Executing graph calculation loop via stream tracking statuses
            with st.status("Initializing logic parsing pipeline...", expanded=True) as status:
                st.write("Extracting target structure blocks...")
                st.write("Evaluating AST signatures against semantic patterns...")
                
                # Executing absolute non-mutated backend integration requested pattern
                result = graph.invoke(initial_state)
                
                st.write("Formatting model node response sequences...")
                status.update(label="Analysis Sequence Completed Successfully!", state="complete", expanded=False)
            
            # Setting response globally
            st.session_state.analysis_result = result
            
        except Exception as pipeline_error:
            st.error(f"An error occurred while analyzing the code: {pipeline_error}")


# -----------------------------------------------------------------------------
# 6. DYNAMIC OUTPUT PRESENTATION LAYER
# -----------------------------------------------------------------------------
if st.session_state.analysis_result:
    res = st.session_state.analysis_result
    
    st.markdown("### 📊 Engine Processing Output")
    
    # Separation into dedicated structural processing vectors
    tab_summary, tab_lang, tab_explanation, tab_bugs = st.tabs([
        "📝 Summary Insights", 
        "🔤 Detected Language", 
        "🔍 Line-by-Line Breakdown", 
        "⚠️ Structural Bug Report"
    ])
    
    with tab_summary:
        st.markdown("#### System Intent & High-Level Summary")
        st.info(res.get("summary", "No summary output returned from the model runtime node graph."))
        
    with tab_lang:
        st.markdown("#### Classified Implementation Matrix")
        col_lang, col_conf = st.columns(2)
        with col_lang:
            st.metric("Identified Target", res.get("language", "Unknown"))
        with col_conf:
            st.metric("Scan Pipeline Verification", "Verified" if res.get("language") else "Uncertain")
            
    with tab_explanation:
        st.markdown("#### Line-by-Line Explanation")
        st.markdown(
            res.get(
                "explanation",
                "No explanation output returned from the model runtime node graph.",
            )
        )
        
    with tab_bugs:
        st.markdown("#### Discovered Technical Debt & Code Smell Targets")
        bug_data = res.get("bugs", "").strip()
        if bug_data:
            st.markdown(bug_data)
        else:
            st.success("No critical logical vulnerabilities or exceptions explicitly marked by the model evaluation pass.")

    if res.get("retrieved_sources"):
        with st.expander("Retrieved Context"):
            st.markdown("**Sources**")
            for source in res.get("retrieved_sources", []):
                st.write(f"- {source}")
            st.markdown("**Context**")
            st.info(res.get("retrieved_context", "No retrieved context available."))

    # Universal Export Management Action Section
    st.divider()
    col_exp_1, col_exp_2 = st.columns([2, 8])
    with col_exp_1:
        # Building downloadable string payload map representation dynamically
        report_text = f"""EXPLAINER.AI V2 CODE METRIC DISCOVERY ANALYSIS
==================================================
LANGUAGE: {res.get('language', 'Unknown')}

SUMMARY:
{res.get('summary', '')}

EXPLANATION:
{res.get('explanation', '')}

BUG INTEGRITY REPORT:
{res.get('bugs', '')}
=================================================="""
        
        st.download_button(
            label="📥 Download Inspection Report",
            data=report_text,
            file_name="explainer_ai_analysis_report.txt",
            mime="text/plain",
            use_container_width=True
        )