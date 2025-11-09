import streamlit as st
import json
import tempfile
import re
from src.main import StatementProcessor
from src.utils.pdf_utils import PDFUtils
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Credit Card Statement Parser",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern fintech design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    /* Main background with gradient */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        min-height: 100vh;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Main container */
    .main .block-container {
        padding-top: 3rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Title styling */
    h1 {
        font-size: 3rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #00d4ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 0.5rem !important;
        letter-spacing: -0.02em;
    }
    
    /* Tagline */
    .tagline {
        text-align: center;
        color: #a0aec0;
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 3rem;
        letter-spacing: 0.01em;
    }
    
    /* Glassmorphism card */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        background: rgba(255, 255, 255, 0.08);
        border-color: rgba(102, 126, 234, 0.5);
        transform: translateY(-2px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.5);
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        padding: 0.75rem 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox > div > div:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(102, 126, 234, 0.5) !important;
        transform: translateY(-1px);
    }
    
    .stSelectbox label {
        color: #e2e8f0 !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Selectbox text and value styling */
    .stSelectbox [data-baseweb="select"] {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #ffffff !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div {
        color: #ffffff !important;
    }
    
    .stSelectbox [data-baseweb="select"] input {
        color: #ffffff !important;
    }
    
    .stSelectbox [data-baseweb="select"] span {
        color: #ffffff !important;
    }
    
    /* Selectbox dropdown value */
    [data-baseweb="select"] > div:first-child {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] > div:first-child > div {
        color: #ffffff !important;
    }
    
    /* Selectbox dropdown */
    [data-baseweb="select"] {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #ffffff !important;
    }
    
    /* Make selectbox input area text visible */
    [data-baseweb="select"] > div:first-child {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] > div:first-child > div {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #ffffff !important;
    }
    
    
    /* Ensure all text in selectbox is visible */
    .stSelectbox * {
        color: #ffffff !important;
    }
    
    .stSelectbox [class*="css"] {
        color: #ffffff !important;
    }
    
    /* More specific selectors for Streamlit selectbox */
    div[data-baseweb="select"] > div:first-child {
        color: #ffffff !important;
    }
    
    div[data-baseweb="select"] > div:first-child > div {
        color: #ffffff !important;
    }
    
    div[data-baseweb="select"] > div:first-child > div > div {
        color: #ffffff !important;
    }
    
    /* Selectbox value text */
    [data-baseweb="select"] [data-baseweb="select-value"] {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] [data-baseweb="select-value"] span {
        color: #ffffff !important;
    }
    
    /* Override any dark text colors */
    .stSelectbox p,
    .stSelectbox div,
    .stSelectbox span,
    .stSelectbox label {
        color: #ffffff !important;
    }
    
    /* Force white text on all selectbox children */
    .stSelectbox [role="combobox"] {
        color: #ffffff !important;
    }
    
    .stSelectbox [role="combobox"] > div {
        color: #ffffff !important;
    }
    
    /* Ultra-specific selectors for selected value display */
    [data-baseweb="select"] > div:first-child > div:first-child {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] > div:first-child > div:first-child > div {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] > div:first-child > div:first-child > div > div {
        color: #ffffff !important;
    }
    
    /* Target the actual value display */
    [data-baseweb="select"] > div:first-child > div:first-child > div > div > div {
        color: #ffffff !important;
    }
    
    /* Force all text nodes to be white */
    [data-baseweb="select"] > div:first-child * {
        color: #ffffff !important;
    }
    
    /* Override any inline styles */
    [data-baseweb="select"] > div:first-child *[style*="color"] {
        color: #ffffff !important;
    }
    
    /* Target specific BaseWeb classes */
    [class*="Select"] [class*="ValueContainer"] {
        color: #ffffff !important;
    }
    
    [class*="Select"] [class*="SingleValue"] {
        color: #ffffff !important;
    }
    
    /* Nuclear option - force all text in select container */
    .stSelectbox [data-baseweb="select"] * {
        color: #ffffff !important;
    }
    
    /* Ensure placeholder and value are visible */
    [data-baseweb="select"] > div:first-child > div:first-child > div:first-child {
        color: #ffffff !important;
    }
    
    /* Target the text content directly */
    [data-baseweb="select"] > div:first-child > div:first-child > div:first-child > div {
        color: #ffffff !important;
    }
    
    /* Additional BaseWeb specific selectors */
    [data-baseweb="select"] [class*="ValueContainer"] {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] [class*="SingleValue"] {
        color: #ffffff !important;
    }
    
    [data-baseweb="select"] [class*="Input"] {
        color: #ffffff !important;
    }
    
    /* Force text color on all possible nested elements */
    .stSelectbox [data-baseweb="select"] > div > div > div > div > div {
        color: #ffffff !important;
    }
    
    /* Specifically target the selected value text - most important */
    [data-baseweb="select"] [class*="ValueContainer"] [class*="SingleValue"],
    [data-baseweb="select"] [class*="SingleValue"],
    [data-baseweb="select"] > div > div > div > div,
    [data-baseweb="select"] > div:first-child > div:first-child > div:first-child > div:first-child {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    /* Target any span or text node in the select value area */
    [data-baseweb="select"] > div:first-child span,
    [data-baseweb="select"] > div:first-child div,
    [data-baseweb="select"] > div:first-child p {
        color: #ffffff !important;
    }
    
    /* ===== COMPREHENSIVE SELECTBOX TEXT VISIBILITY FIX ===== */
    
    /* Force white text on ALL elements inside selectbox */
    [data-baseweb="select"] * {
        color: #ffffff !important;
    }
    
    /* Selected value display - highest priority */
    [data-baseweb="select"] > div:first-child,
    [data-baseweb="select"] > div:first-child > div,
    [data-baseweb="select"] > div:first-child > div > div,
    [data-baseweb="select"] > div:first-child > div > div > div,
    [data-baseweb="select"] > div:first-child > div > div > div > div {
        color: #ffffff !important;
    }
    
    /* BaseWeb specific classes for selected value */
    [class*="SelectValueContainer"],
    [class*="SelectSingleValue"],
    [class*="SelectInput"],
    [class*="SelectPlaceholder"] {
        color: #ffffff !important;
    }
    
    /* Dropdown menu styling - ensure options are visible */
    [data-baseweb="popover"] {
        background: rgba(20, 20, 40, 0.98) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5) !important;
    }
    
    /* Dropdown menu list */
    [data-baseweb="menu"] {
        background: transparent !important;
        padding: 0.5rem 0 !important;
    }
    
    /* Dropdown menu items */
    [data-baseweb="menu"] li,
    [data-baseweb="menu"] li > div,
    [data-baseweb="menu"] li > div > div {
        color: #ffffff !important;
        background: transparent !important;
        padding: 0.75rem 1rem !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }
    
    /* Dropdown menu items hover state */
    [data-baseweb="menu"] li:hover,
    [data-baseweb="menu"] li:hover > div,
    [data-baseweb="menu"] li:hover > div > div {
        background: rgba(102, 126, 234, 0.3) !important;
        color: #ffffff !important;
    }
    
    /* Dropdown menu items active/selected state */
    [data-baseweb="menu"] li[aria-selected="true"],
    [data-baseweb="menu"] li[aria-selected="true"] > div,
    [data-baseweb="menu"] li[aria-selected="true"] > div > div {
        background: rgba(102, 126, 234, 0.4) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    /* Override any inline color styles */
    [data-baseweb="select"] *[style*="color"],
    [data-baseweb="select"] *[style*="Color"] {
        color: #ffffff !important;
    }
    
    /* Force text color on input elements */
    [data-baseweb="select"] input,
    [data-baseweb="select"] input::placeholder {
        color: #ffffff !important;
    }
    
    /* Ensure all text nodes are white */
    [data-baseweb="select"] ::selection {
        background: rgba(102, 126, 234, 0.5) !important;
        color: #ffffff !important;
    }
    
    /* Target any text content directly */
    [data-baseweb="select"] > div:first-child > div:first-child {
        color: #ffffff !important;
    }
    
    /* Additional BaseWeb component selectors */
    [class*="baseweb-select"] * {
        color: #ffffff !important;
    }
    
    /* Ensure dropdown arrow is visible */
    [data-baseweb="select"] svg {
        fill: #ffffff !important;
        color: #ffffff !important;
    }
    
    /* Force white color on all possible text containers */
    .stSelectbox [data-baseweb="select"] > div:first-child > div:first-child,
    .stSelectbox [data-baseweb="select"] > div:first-child > div:first-child > div {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    /* File uploader styling */
    .uploadedFile {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 2px dashed rgba(102, 126, 234, 0.3) !important;
        border-radius: 16px !important;
        padding: 2rem !important;
        transition: all 0.3s ease !important;
    }
    
    .uploadedFile:hover {
        border-color: rgba(102, 126, 234, 0.6) !important;
        background: rgba(255, 255, 255, 0.08) !important;
    }
    
    /* File uploader container */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px) !important;
        border: 2px dashed rgba(102, 126, 234, 0.3) !important;
        border-radius: 16px !important;
        padding: 2rem !important;
        transition: all 0.3s ease !important;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(102, 126, 234, 0.6) !important;
        background: rgba(255, 255, 255, 0.08) !important;
    }
    
    [data-testid="stFileUploader"] > div {
        background: transparent !important;
    }
    
    /* Info box */
    .info-box {
        background: rgba(59, 130, 246, 0.1);
        border-left: 4px solid #3b82f6;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin: 1.5rem 0;
        color: #bfdbfe;
        font-size: 0.95rem;
    }
    
    /* Success message */
    .stSuccess {
        background: rgba(16, 185, 129, 0.1) !important;
        border: 1px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 12px !important;
        color: #6ee7b7 !important;
        padding: 1rem 1.5rem !important;
    }
    
    /* Error message */
    .stError {
        background: rgba(239, 68, 68, 0.1) !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        border-radius: 12px !important;
        color: #fca5a5 !important;
        padding: 1rem 1.5rem !important;
    }
    
    /* Results card */
    .result-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .result-card h3 {
        color: #667eea;
        font-weight: 600;
        font-size: 1.25rem;
        margin-bottom: 1rem;
    }
    
    .result-item {
        display: flex;
        justify-content: space-between;
        padding: 0.75rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .result-item:last-child {
        border-bottom: none;
    }
    
    .result-label {
        color: #a0aec0;
        font-weight: 500;
    }
    
    .result-value {
        color: #ffffff;
        font-weight: 600;
    }
    
    .amount-value {
        color: #00d4ff;
        font-size: 1.1rem;
        font-weight: 700;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem 0;
        margin-top: 4rem;
        color: #64748b;
        font-size: 0.9rem;
        border-top: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .footer a {
        color: #667eea;
        text-decoration: none;
        transition: color 0.3s ease;
    }
    
    .footer a:hover {
        color: #00d4ff;
    }
    
    /* Spinner styling */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.03) !important;
        border-radius: 8px !important;
        color: #a0aec0 !important;
    }
    
    /* JSON output */
    .stJson {
        background: rgba(0, 0, 0, 0.3) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
    }
    
    /* Subheader styling */
    h3 {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        margin-top: 1.5rem !important;
    }
    
    /* Text area styling */
    .stTextArea textarea {
        background: rgba(0, 0, 0, 0.3) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
    }

/* ===== VIVID DARK THEME SELECT DROPDOWN ===== */
select, .stSelectbox select, .stSelectbox input {
  color: #fff !important;
  background: #222443 !important;
  border: 1.5px solid #3252de !important;
  border-radius: 8px !important;
  font-weight: 500 !important;
}
[data-baseweb="select"] {
  background: #24284a !important;
  color: #fff !important;
  border: 1.5px solid #3252de !important;
  border-radius: 10px !important;
  font-weight: 500 !important;
}
[data-baseweb="select"] [class*="ValueContainer"],
[data-baseweb="select"] [class*="SingleValue"],
.stSelectbox > div > div {
  color: #fff !important;
  font-weight: 500 !important;
}
[data-baseweb="select"] svg {
  color: #fff !important;
  fill: #fff !important;
}
[data-baseweb="popover"], [data-baseweb="menu"] {
  background: #20213a !important;
  border: 1.5px solid #3252de !important;
  border-radius: 10px !important;
  box-shadow: 0 6px 32px #232e5973 !important;
}
[data-baseweb="menu"] li,
[data-baseweb="menu"] li > div,
[data-baseweb="menu"] li > div > div {
  color: #fff !important;
  background: transparent !important;
  padding: 0.8rem 1.2rem !important;
  border-radius: 8px !important;
  transition: all 0.2s;
}
[data-baseweb="menu"] li[aria-selected="true"],
[data-baseweb="menu"] li[aria-selected="true"] *,
[data-baseweb="menu"] li:hover,
[data-baseweb="menu"] li:hover * {
  background: #2B388F !important;
  color: #fff !important;
  font-weight: 700 !important;
}
[data-baseweb="select"] [class*="Placeholder"] {
  color: #a8b1d5 !important;
  opacity: 1 !important;
}
[data-baseweb="select"] input,
[data-baseweb="select"] input::placeholder {
  color: #fff !important;
}
.stButton > button {
  background: linear-gradient(90deg,#3252de,#6d83ff) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 8px !important;
  padding: 0.75rem 1.6rem !important;
  font-size: 1.08rem !important;
  font-weight: 700 !important;
  box-shadow: 0 2px 12px 0 rgba(56,89,255,0.09) !important;
  transition: background 0.20s, box-shadow 0.20s;
}
.stButton > button:hover {
  background: linear-gradient(92deg,#3f5ceb,#698dfa) !important;
  color: #fff !important;
  box-shadow: 0 4px 18px 0 rgba(72,112,255,0.14) !important;
  transform: translateY(-2px);
}
</style>

<script>
    // Force selectbox text to be visible (comprehensive fix)
    function fixSelectboxText() {
        // Fix selected value display
        const selectboxes = document.querySelectorAll('[data-baseweb="select"]');
        selectboxes.forEach(select => {
            // Force white color on the select element itself
            select.style.color = '#ffffff';
            select.style.setProperty('color', '#ffffff', 'important');
            
            // Find the value container - this is where the selected text is displayed
            const valueContainer = select.querySelector('[class*="ValueContainer"]') || 
                                   select.querySelector('[class*="SingleValue"]') ||
                                   select.querySelector('div > div > div') ||
                                   select.querySelector('div:first-child > div:first-child');
            
            if (valueContainer) {
                // Force white text color on the value container
                valueContainer.style.color = '#ffffff';
                valueContainer.style.setProperty('color', '#ffffff', 'important');
                
                // Also set color on all children of value container
                const children = valueContainer.querySelectorAll('*');
                children.forEach(child => {
                    child.style.color = '#ffffff';
                    child.style.setProperty('color', '#ffffff', 'important');
                });
            }
            
            // Find all nested divs and force white color
            const allDivs = select.querySelectorAll('div');
            allDivs.forEach(div => {
                if (div.textContent && div.textContent.trim() !== '' && div.textContent.trim().length < 50) {
                    div.style.color = '#ffffff';
                    div.style.setProperty('color', '#ffffff', 'important');
                }
            });
            
            // Force white text color on ALL children
            const allChildren = select.querySelectorAll('*');
            allChildren.forEach(child => {
                child.style.color = '#ffffff';
                child.style.setProperty('color', '#ffffff', 'important');
            });
        });
        
        // Fix dropdown menu items
        const menuItems = document.querySelectorAll('[data-baseweb="menu"] li');
        menuItems.forEach(item => {
            item.style.color = '#ffffff';
            item.style.setProperty('color', '#ffffff', 'important');
            
            const itemChildren = item.querySelectorAll('*');
            itemChildren.forEach(child => {
                child.style.color = '#ffffff';
                child.style.setProperty('color', '#ffffff', 'important');
            });
        });
    }
    
    // Run on page load
    window.addEventListener('load', fixSelectboxText);
    
    // Run after a short delay to catch dynamically loaded content
    setTimeout(fixSelectboxText, 100);
    setTimeout(fixSelectboxText, 500);
    setTimeout(fixSelectboxText, 1000);
    
    // Watch for changes in the selectbox
    const observer = new MutationObserver(fixSelectboxText);
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
    
    // Also watch for when dropdown opens
    document.addEventListener('click', function(e) {
        if (e.target.closest('[data-baseweb="select"]')) {
            setTimeout(fixSelectboxText, 50);
            setTimeout(fixSelectboxText, 200);
        }
    });
    
    // Watch for focus events on selectbox
    document.addEventListener('focusin', function(e) {
        if (e.target.closest('[data-baseweb="select"]')) {
            setTimeout(fixSelectboxText, 50);
        }
    });
    
    // Continuous check every 500ms for the first 5 seconds
    let checkCount = 0;
    const intervalId = setInterval(function() {
        fixSelectboxText();
        checkCount++;
        if (checkCount >= 10) {
            clearInterval(intervalId);
        }
    }, 500);
</script>
""", unsafe_allow_html=True)

# Header Section
st.markdown('<h1>Credit Card Statement Parser</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="tagline">Extract key insights from your credit card statements securely and instantly.</p>',
    unsafe_allow_html=True
)

# Remove columns for select box - start main area as simple upload
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "📄 Upload Statement",
    type="pdf",
    help="Maximum file size: 200MB. PDF format only.",
    key="file_uploader"
)
st.markdown('</div>', unsafe_allow_html=True)

# Info box for requirements
if not uploaded_file:
    st.markdown(
        '<div class="info-box">'
        '💡 <strong>File Requirements:</strong> Maximum 200MB per file • PDF format only • '
        'Supports: HDFC, Axis Bank (including Flipkart Axis), SBI, ICICI, DCB, and more!<br>'
        'Bank format is detected automatically.'
        '</div>',
        unsafe_allow_html=True
    )

# Process uploaded file
if uploaded_file:
    # Save uploaded file temporarily
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir) / "statement.pdf"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        
        # Process the file
        try:
            # Create debug container
            debug_container = st.expander("🔍 Debug Information", expanded=False)
            
            processor = StatementProcessor()
            
            # Processing with spinner
            with st.spinner("🔄 Processing your statement... Please wait."):
                # First get the raw text
                text = PDFUtils.extract_text_from_pdf(str(temp_path), use_ocr=False)
                
                with debug_container:
                    st.text_area("Extracted Raw Text", text, height=200, key="raw_text")
                    
                    # Try to find payment summary section
                    payment_section = re.search(r'PAYMENT\s+SUMMARY.*?(?=\n\n|\Z)', text, re.DOTALL | re.IGNORECASE)
                    if payment_section:
                        st.text_area("Payment Summary Section", payment_section.group(0), height=100, key="payment_summary")
                    
                    # Look for all dates in the text
                    all_dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b', text)
                    if all_dates:
                        st.write("All dates found in document:", all_dates)
                    
                    # Look specifically for date ranges
                    date_ranges = re.findall(r'(\d{1,2}[/-]\d{1,2}[/-]\d{4})\s*(?:to|-)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{4})', text)
                    if date_ranges:
                        st.write("Date ranges found:", date_ranges)
                
                # Auto-detect bank (no manual selection needed)
                result = processor.process_file(str(temp_path), use_ocr=False, bank=None)
            
            # Success message
            st.success(f"✅ Statement processed successfully! Detected bank: **{result.issuer}**")
            
            # Results section with glassmorphism cards
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            
            # Display extracted data in two columns
            result_col1, result_col2 = st.columns(2)
            
            with result_col1:
                st.markdown('<h3>📋 Statement Details</h3>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="result-item">
                    <span class="result-label">Issuer:</span>
                    <span class="result-value">{result.issuer}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Card ending in:</span>
                    <span class="result-value">****{result.card_last4}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Billing Period:</span>
                    <span class="result-value">{result.billing_period.start} to {result.billing_period.end}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Due Date:</span>
                    <span class="result-value">{result.due_date}</span>
                </div>
                """, unsafe_allow_html=True)
            
            with result_col2:
                st.markdown('<h3>💰 Amount Details</h3>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="result-item">
                    <span class="result-label">Total Amount Due:</span>
                    <span class="amount-value">₹{result.total_due:,.2f}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Minimum Amount Due:</span>
                    <span class="amount-value">₹{result.min_due:,.2f}</span>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # JSON output in expander
            with st.expander("📊 Raw JSON Output", expanded=False):
                st.json(json.loads(result.model_dump_json()))
            
        except Exception as e:
            st.error(f"❌ Error processing statement: {str(e)}")
            st.info("💡 Please ensure your PDF is a valid credit card statement and try again.")

# Footer
st.markdown(
    '<div class="footer">'
    'Created with ❤️ by <strong>Atharv Kulkarni</strong> ✨'
    '</div>',
    unsafe_allow_html=True
)
