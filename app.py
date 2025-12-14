import streamlit as st
import sys
import os
import io
import contextlib
import pandas as pd

# Add source directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.lexer import Lexer
from src.parser import Parser
from src.semantics import SemanticAnalyzer
from src.icg import ICGGenerator

from src.vm import SimpleVM

st.set_page_config(
    page_title="UrduLang Compiler",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="⚡"
)

# Custom CSS for "Real IDE" Look (VS Code Light Theme inspired)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global Reset & Font */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #e0e0e0;
    }

    /* Main App Background */
    .stApp {
        background-color: #0d1117; /* GitHub Dark Dimmed / VS Code Black */
    }

    /* Top Navigation Bar Simulation */
    .navbar {
        display: flex;
        align-items: center;
        padding: 0.5rem 1rem;
        border-bottom: 1px solid #30363d;
        background-color: #161b22;
        margin-bottom: 1rem;
        font-size: 0.9rem;
    }
    .navbar-brand {
        font-weight: 600;
        margin-right: 2rem;
        color: #e0e0e0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .badge {
        background-color: #21262d;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        color: #8b949e;
        border: 1px solid #30363d;
    }

    /* Code Editor Container */
    .editor-container {
        border: 1px solid #30363d;
        border-radius: 6px;
        overflow: hidden;
    }
    
    /* Text Area (Actual Editor) */
    .stTextArea textarea {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 14px;
        line-height: 1.6;
        background-color: #0d1117;
        border: 1px solid #30363d;
        color: #e0e0e0 !important;
        padding: 1rem;
    }
    .stTextArea textarea:focus {
        box-shadow: none;
        border: 1px solid #58a6ff; /* Blue border on focus */
    }

    /* Buttons (Primary Action) */
    div.stButton > button {
        background-color: #238636; /* GitHub Green */
        color: white;
        border: 1px solid rgba(240,246,252,0.1);
        font-weight: 600;
        padding: 0.35rem 1rem;
        font-size: 0.9rem;
        border-radius: 6px;
        transition: 0.2s;
        box-shadow: 0 0 transparent;
        width: 100%;
    }
    div.stButton > button:hover {
        background-color: #2ea043;
        border-color: rgba(240,246,252,0.1);
        color: white;
    }
    
    /* Tabs (VS Code style) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0px;
        background-color: #161b22;
        padding: 0 0.5rem;
        border-bottom: 1px solid #30363d;
        margin-bottom: 0;
    }
    .stTabs [data-baseweb="tab"] {
        height: 35px;
        border-radius: 0;
        background-color: transparent;
        color: #8b949e;
        font-size: 0.85rem;
        padding: 0 1rem;
        border: none;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #21262d;
        color: #e0e0e0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0d1117;
        color: #e0e0e0 !important;
        border-top: 2px solid #f78166; /* Orange accent */
        border-bottom: none;
    }

    /* Status Bar */
    .status-bar {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        height: 25px;
        background-color: #007acc; /* VS Code Blue */
        color: white;
        display: flex;
        align-items: center;
        padding: 0 1rem;
        font-size: 0.75rem;
        font-family: 'Inter', sans-serif;
        z-index: 1000;
        justify-content: space-between;
    }
    
    /* Headers */
    h3, h4 {
        font-weight: 600;
        color: #e0e0e0;
        margin-bottom: 0.5rem;
        font-size: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Scrollbars */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    ::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 5px;
    }
    ::-webkit-scrollbar-track {
        background: #0d1117;
    }

    /* DataFrames */
    [data-testid="stDataFrame"] {
        background-color: #161b22;
        border: 1px solid #30363d;
    }
    
    /* Code blocks in output */
    code {
        color: #e0e0e0;
        background-color: #161b22; 
    }

</style>
""", unsafe_allow_html=True)

# --- Navbar ---
st.markdown("""
<div class="navbar">
    <div class="navbar-brand">
        <span style="font-size: 1.2rem;"></span> UrduLang Compiler
    </div>
    <div style="flex-grow:1"></div>
    <span class="badge">v1.2.0</span>
</div>
""", unsafe_allow_html=True)

# --- Default Code ---
default_code = """// ایک سادہ اردو پروگرام
عدد start = 1;
عدد end = 5;

لکھو(start);

جب تک (start < end) {
    start = start + 1;
    اگر (start == 3) {
        لکھو(100); 
    } ورنہ {
        لکھو(start);
    }
}"""

# --- Main Layout ---
# --- Main Layout ---
left_col, right_col = st.columns([1, 1], gap="medium")

with left_col:
    # Header & Toolbar
    c1, c2 = st.columns([3, 1])
    with c1:
        st.markdown("### Code Editor")
        st.caption("write your code below")
    with c2:
        st.markdown("<br>", unsafe_allow_html=True)
        compile_btn = st.button("▶ Run", type="primary", key="run_btn")

    # Editor Code
    code_input = st.text_area("Code", value=default_code, height=550, key="source_code", label_visibility="collapsed")

with right_col:
    st.markdown("### 🖥️ Terminal & Output")
    st.caption("Build & Debug Console")
    
    if compile_btn:
        # Create Tabs
        tab_output, tab1, tab2, tab3, tab4, tab5 = st.tabs(["TERMINAL", "TOKENS", "AST", "SEMANTICS", "TAC", "LOGS"])
        
        # Capture Logs
        log_output = io.StringIO()
        
        # Variables
        tokens = []
        ast = None
        icg_code = []
        program_output = ""
        parse_error = None
        semantic_error = None

        try:
            with contextlib.redirect_stdout(log_output):
                print("--- Build Started ---")
                
                # --- Lexical Analysis ---
                print(f"> Compiling (Length: {len(code_input)})...")
                lexer = Lexer(code_input)
                tokens = lexer.tokenize()
                
                # --- Parsing ---
                try:
                    parser = Parser(tokens)
                    ast = parser.parse()
                except Exception as e:
                    parse_error = str(e)
                    print(f"Error: {parse_error}")

                # --- Semantic Analysis ---
                if ast:
                    try:
                        analyzer = SemanticAnalyzer()
                        analyzer.visit(ast)
                    except Exception as e:
                        semantic_error = str(e)
                        print(f"Propblem: {semantic_error}")
                
                # --- ICG ---
                if ast and not semantic_error:
                    icg = ICGGenerator()
                    icg.generate(ast)
                    icg_code = icg.code

                # --- Execution ---
                print("> Executing...")
                if icg_code:
                    try:
                        vm = SimpleVM(icg_code)
                        program_output = vm.run()
                        print("> Process finished with exit code 0")
                    except Exception as e:
                        program_output = f"Runtime Error: {e}"
                        print(f"Runtime Error: {e}")
                else:
                    program_output = "Build Failed. See Logs."

            # --- UI Display ---
            with tab_output:
                if program_output:
                    st.code(program_output, language="text")
                elif icg_code:
                     st.info("Process finished with no output.")
                else:
                    st.error("Build failed. Check Logs tab.")
            
            with tab1:
                # Tokens
                if tokens:
                    df = pd.DataFrame([{"Type": t.type, "Value": t.value, "Line": t.line} for t in tokens])
                    st.dataframe(df, use_container_width=True, hide_index=True)
            
            with tab2:
                if ast: st.code(str(ast))
            
            with tab3:
                if semantic_error: st.error(semantic_error)
                elif ast: st.success("No Semantic Errors found.")
            
            with tab4:
                if icg_code:
                    df = pd.DataFrame(icg_code, columns=["Op", "Arg1", "Arg2", "Res"])
                    st.dataframe(df.fillna(""), use_container_width=True, hide_index=True)
            
            with tab5:
                # Logs
                st.code(log_output.getvalue(), language="text")

        except Exception as e:
            st.error(f"Internal Error: {e}")
            
    else:
        # Placeholder for empty state
        st.info("Ready. Click 'Run Build Task' to start.")

# --- Status Bar ---
st.markdown("""
<div class="status-bar">
    <div style="display:flex; gap:1rem;">
        <span>main.urdu</span>
        <span>UrduLang</span>
    </div>
    <div style="display:flex; gap:1rem;">
        <span>Ln 12, Col 4</span>
        <span>UTF-8</span>
        <span>Spaces: 4</span>
        <span>🔔</span>
    </div>
</div>
""", unsafe_allow_html=True)


