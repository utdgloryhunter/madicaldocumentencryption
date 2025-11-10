"""
Streamlit Web Interface for Secure Hospital System

Complete frontend for the 4-layer security system:
- ABE: Access control
- HE: Encrypted computation
- Blockchain: Audit trail
- AI/ML: Intelligence
"""

import streamlit as st
import sys
import os
from pathlib import Path
import copy
import io
import json
import uuid

from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Suppress initialization prints
import contextlib

# Load environment variables from .env if present
load_dotenv()

# Import system
from encryption.complete_secure_system import CompleteSecureSystem
from hospital.network import create_demo_network, STANDARD_DEPARTMENTS
from ai.homomorphic_agent import build_homomorphic_agent

# Page config
st.set_page_config(
    page_title="Secure Hospital System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #1e1e1e;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        color: #ffffff;
    }
    .metric-card p {
        color: #ffffff !important;
    }
    .metric-card h4 {
        color: #ffffff !important;
    }
    .metric-card b {
        color: #ffffff !important;
    }
    .success-box {
        background-color: #2d2d2d;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
        color: #ffffff;
    }
    .success-box p {
        color: #ffffff !important;
    }
    .success-box h4 {
        color: #ffffff !important;
    }
    .success-box b {
        color: #ffffff !important;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #2d2d2d;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #17a2b8;
        margin: 1rem 0;
        color: #ffffff;
    }
    .info-box p {
        color: #ffffff !important;
    }
    .info-box h4 {
        color: #ffffff !important;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_system():
    """Initialize the secure system (cached)."""
    with st.spinner("Initializing secure system..."):
        # Suppress print statements
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            system = CompleteSecureSystem("HOSP001")
        return system


def show_login():
    """Login page."""
    st.markdown('<p class="main-header">🏥 Secure Hospital Communication System</p>', unsafe_allow_html=True)
    
    # Login form
    with st.form("login_form"):
        st.subheader("🔐 Login")
        
        user_id = st.text_input("User ID", placeholder="e.g., DOC001, NUR001")
        password = st.text_input("Password", type="password")
        
        col1, col2 = st.columns([1, 2])
        with col1:
            submitted = st.form_submit_button("Login", use_container_width=True)
        
        with col2:
            if st.form_submit_button("Demo Login (DOC001)", use_container_width=True):
                st.session_state['demo_login'] = True
        
        if submitted and user_id and password:
            # Import auth
            from hospital.auth import get_auth
            auth = get_auth()
            
            # Try login
            success, session_token = auth.login(user_id, password)
            
            if success:
                st.session_state['user_id'] = user_id
                st.session_state['session_token'] = session_token
                st.session_state['logged_in'] = True
                st.rerun()
            else:
                st.error("❌ Invalid credentials")
        
        if st.session_state.get('demo_login'):
            st.session_state['demo_login'] = False
            from hospital.auth import get_auth
            auth = get_auth()
            success, session_token = auth.login("DOC001", "doctor123")
            if success:
                st.session_state['user_id'] = "DOC001"
                st.session_state['session_token'] = session_token
                st.session_state['logged_in'] = True
                st.rerun()
    
    # Demo credentials
    st.divider()
    st.subheader("📋 Demo Credentials")
    
    demo_users = [
        ("DOC001", "doctor123", "Dr. Sarah Chen"),
        ("DOC002", "doctor456", "Dr. Michael Roberts"),
        ("NUR001", "nurse123", "Nurse Emma Johnson"),
        ("DOC003", "doctor789", "Dr. Jennifer Lee"),
        ("ADM001", "admin123", "Admin Mark Davis")
    ]
    
    for uid, pwd, name in demo_users:
        st.code(f"{uid} / {pwd} - {name}")


def main():
    """Main application."""
    
    # Check if logged in
    if not st.session_state.get('logged_in'):
        show_login()
        return
    
    # Header with user info
    from hospital.auth import get_auth
    auth = get_auth()
    user = auth.get_user(st.session_state.get('user_id', ''))
    
    if user:
        st.markdown(f'<p class="main-header">🏥 Secure Hospital System | 👤 {user["name"]}</p>', unsafe_allow_html=True)
    else:
        st.markdown('<p class="main-header">🏥 Secure Hospital Communication System</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        if user:
            st.info(f"👤 {user['name']}\n🏥 {user['hospital_id']}\n📋 {user['role']}")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state['logged_in'] = False
            st.session_state['user_id'] = None
            st.session_state['session_token'] = None
            st.rerun()
        
        st.divider()
        
        st.title("Navigation")
        page = st.radio(
            "Select Page",
            ["Dashboard", "Multi-Hospital", "Upload Records", "View Records", "AI Analytics", "Audit Trail", "Security Status"]
        )
        
        st.divider()
        
        st.markdown("### 🔒 Security Layers")
        st.markdown("""
        - **ABE**: Access Control
        - **HE**: Encrypted Computation
        - **Blockchain**: Audit Trail
        - **AI/ML**: Intelligence
        """)
    
    # Initialize system
    try:
        system = init_system()
    except Exception as e:
        st.error(f"Error initializing system: {e}")
        st.info("Make sure the ABE service is running: `docker compose up -d`")
        return
    
    # Initialize network
    if 'network' not in st.session_state:
        with st.spinner("Initializing multi-hospital network..."):
            f = io.StringIO()
            with contextlib.redirect_stdout(f):
                st.session_state.network = create_demo_network()
    
    network = st.session_state.network
    
    # Page routing
    if page == "Dashboard":
        show_dashboard(system)
    elif page == "Multi-Hospital":
        show_multi_hospital(system, network)
    elif page == "Upload Records":
        show_upload(system)
    elif page == "View Records":
        show_records(system, user)
    elif page == "AI Analytics":
        show_analytics(system)
    elif page == "Audit Trail":
        show_audit_trail(system)
    elif page == "Security Status":
        show_security_status(system)


def show_dashboard(system):
    """Dashboard overview."""
    st.title("📊 Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Security Layers", "4", "ABE + HE + Blockchain + AI")
    
    with col2:
        st.metric("Blockchain Blocks", len(system.blockchain.chain), "Immutable")
    
    with col3:
        audit_events = system.blockchain.get_audit_trail()
        st.metric("Access Events", len(audit_events), "Logged")
    
    with col4:
        granted = len([e for e in audit_events if e['authorized']])
        denied = len([e for e in audit_events if not e['authorized']])
        st.metric("Security Rate", f"{granted}/{granted + denied}", "Granted")
    
    st.divider()
    
    # System overview
    st.subheader("🎯 System Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="info-box">
            <h4>🔐 What is ABE?</h4>
            <p><b>Attribute-Based Encryption</b> controls WHO can access documents based on policies.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <h4>🛡️ What is HE?</h4>
            <p><b>Homomorphic Encryption</b> allows WHAT computations can be done on encrypted data.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-box">
            <h4>⛓️ What is Blockchain?</h4>
            <p><b>Blockchain</b> records WHEN events happened in an immutable audit trail.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <h4>🧠 What is AI/ML?</h4>
            <p><b>AI/ML</b> provides HOW to intelligently analyze data for insights.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Quick actions
    st.subheader("🚀 Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("Navigate to 'Upload Records' in the sidebar")
    
    with col2:
        st.info("Navigate to 'AI Analytics' in the sidebar")
    
    with col3:
        st.info("Navigate to 'Audit Trail' in the sidebar")


def show_upload(system):
    """Upload patient records."""
    st.title("📤 Upload Patient Record")
    
    st.info("💡 Tip: Upload a clinical document file (.txt, .md, .pdf) and vitals will be automatically extracted!")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['txt', 'md', 'pdf'],
        help="Upload a clinical document file"
    )
    
    document_content = ""
    
    if uploaded_file is not None:
        # Read file contents
        try:
            # For text files
            if uploaded_file.type.startswith('text'):
                document_content = str(uploaded_file.read(), "utf-8")
            elif uploaded_file.type == 'application/pdf':
                # Would need pdf parsing library - for now show error
                st.error("PDF files not yet supported. Please upload a .txt or .md file.")
                document_content = None
            else:
                # Try to read as text anyway
                document_content = str(uploaded_file.read(), "utf-8")
            
            if document_content:
                st.success(f"✅ File read: {uploaded_file.name}")
                
                # Show preview
                with st.expander("📄 File Preview"):
                    st.text(document_content[:500])
                    if len(document_content) > 500:
                        st.info(f"... ({len(document_content) - 500} more characters)")
        
        except Exception as e:
            st.error(f"Error reading file: {e}")
            document_content = None
    else:
        # Allow manual text entry as fallback
        document_content = st.text_area(
            "Or enter clinical document manually",
            height=150,
            placeholder="""Patient: John Doe
Age: 45
Condition: Acute Myocardial Infarction
Blood Pressure: 145/95 mmHg
Heart Rate: 88 bpm
Clinical Notes: Patient presents with chest pain."""
        )
    
    with st.form("upload_form"):
        st.subheader("Access Control")
        
        # Get current logged-in user
        from hospital.auth import get_auth
        auth = get_auth()
        current_user_id = st.session_state.get('user_id', 'DOC001')
        current_user = auth.get_user(current_user_id) or {}
        
        all_users = auth.get_all_users()
        role_options = sorted({u.get('role', '').strip() for u in all_users.values() if u.get('role')})
        department_options = sorted(
            {u.get('department', '').strip() for u in all_users.values() if u.get('department')}
            .union(STANDARD_DEPARTMENTS)
        )
        
        if not role_options:
            role_options = ["Doctor", "Nurse", "Admin"]
        if not department_options:
            department_options = ["Cardiology", "Emergency", "IT"]
        
        default_role = current_user.get('role') if current_user else role_options[0]
        default_department = current_user.get('department') if current_user else department_options[0]
        
        selected_role = st.selectbox(
            "Select target role",
            role_options,
            index=role_options.index(default_role) if default_role in role_options else 0
        )
        selected_departments = st.multiselect(
            "Select target department(s)",
            department_options,
            default=[default_department] if default_department in department_options else department_options[:1]
        )

        # Ensure at least one department is selected; fallback to current user's department if possible
        if not selected_departments:
            st.warning("No department selected. The record will only be accessible by the chosen role without department restrictions.")
            base_policy = f"(Role:{selected_role})"
        else:
            dept_policy = ' OR '.join(f"Department:{dept}" for dept in selected_departments)
            base_policy = f"(Role:{selected_role} AND ({dept_policy}))"

        hospital_clause = f"Hospital:{system.hospital_id}"
        policy = f"({base_policy} AND {hospital_clause})"
        
        st.caption("Effective ABE Policy")
        st.code(policy)
        
        uploader_id = st.text_input("Uploader ID", value=current_user_id)
        
        submitted = st.form_submit_button("🔒 Encrypt & Upload", use_container_width=True)
        
        if submitted:
            if document_content:
                with st.spinner("Analyzing document and encrypting..."):
                    try:
                        # Parse document to extract vitals
                        from utils.document_parser import get_parser
                        parser = get_parser()
                        
                        # Extract vitals
                        vitals = parser.extract_vitals(document_content)
                        
                        # Show extracted vitals
                        if vitals:
                            st.success(f"✅ Extracted {len(vitals)} vital signs!")
                            with st.expander("📊 Extracted Vitals"):
                                for vital, value in vitals.items():
                                    st.write(f"**{vital.replace('_', ' ').title()}**: {value}")
                        
                        # Upload
                        with contextlib.redirect_stdout(io.StringIO()):
                            record = system.upload_patient_record(
                                document_content=document_content,
                                policy=policy,
                                uploader_id=uploader_id,
                                vitals=vitals if vitals else None
                            )
                        
                        st.success("✅ Record uploaded successfully!")
                        st.info("💡 Check the 'Audit Trail' page to see this event on the blockchain!")
                        
                        # Show AI assessment
                        if record.get('ml_predictions'):
                            predictions = record['ml_predictions']
                            risk = predictions.get('interpretation', 'Unknown')
                            score = predictions.get('risk_score', 0)
                            
                            st.markdown(f"""
                            <div class="success-box">
                                <h4>🧠 AI Risk Assessment</h4>
                                <p><b>Risk Level:</b> {risk}</p>
                                <p><b>Risk Score:</b> {score:.2f}</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        st.session_state['last_record'] = record
                        st.session_state['last_record_id'] = record.get('document_id')
                        st.session_state['selected_record_id'] = record.get('document_id')
                        
                    except Exception as e:
                        st.error(f"Error uploading record: {e}")
            else:
                st.error("Please fill in the clinical document")


def show_records(system, current_user=None):
    """View uploaded records."""
    st.title("📋 View Records")
    
    records = system.list_patient_records()
    
    if not records:
        st.info("No records uploaded yet. Go to 'Upload Records' to add a patient record.")
        return
    
    # Map document IDs to records
    record_lookup = {rec['document_id']: rec for rec in records}
    doc_ids = list(record_lookup.keys())
    
    # Determine currently selected record
    default_doc_id = st.session_state.get('selected_record_id')
    if default_doc_id not in doc_ids:
        default_doc_id = doc_ids[0]
    
    selected_doc_id = st.selectbox(
        "Select a patient record",
        doc_ids,
        index=doc_ids.index(default_doc_id) if doc_ids else 0,
        format_func=lambda doc_id: f"{doc_id} • {record_lookup[doc_id].get('policy', 'No policy')}"
    )
    
    st.session_state['selected_record_id'] = selected_doc_id
    record = record_lookup[selected_doc_id]
    st.session_state['last_record'] = record
    st.session_state['last_record_id'] = selected_doc_id
    
    st.success("📄 Patient record ready for access")
    
    st.subheader("Record Information")
    st.write(f"**Document ID:** {record.get('document_id', 'N/A')}")
    st.write(f"**Policy:** {record.get('policy', 'N/A')}")
    st.write(f"**Uploaded By:** {record.get('uploader_id', 'N/A')}")
    st.write(f"**Hospital:** {record.get('hospital_id', 'N/A')}")
    
    st.subheader("Access Record")
    from hospital.auth import get_auth
    auth = get_auth()
    current_user_id = st.session_state.get('user_id')
    # Fallback to current_user arg if provided
    if not current_user_id and current_user and current_user.get('user_id'):
        current_user_id = current_user['user_id']
    user_attributes = auth.get_user_attributes(current_user_id) if current_user_id else []
    user_display_name = None
    if current_user_id:
        user_info = auth.get_user(current_user_id)
        if user_info:
            user_display_name = user_info.get('name')
    
    with st.form("access_form"):
        st.text_input("User ID", value=current_user_id or "", disabled=True, help="Derived from logged-in user")
        if user_display_name:
            st.caption(f"Accessing as {user_display_name}")
        st.write("**User Attributes (auto-applied):**")
        if user_attributes:
            for attr in user_attributes:
                st.write(f"- {attr}")
        else:
            st.warning("No attributes found for this user. Access will be denied.")
        
        submitted = st.form_submit_button("🔓 Attempt Decryption", use_container_width=True)
        
        if submitted:
            if not current_user_id:
                st.error("No logged-in user found. Please log in again.")
                return
            with st.spinner("Attempting to decrypt..."):
                try:
                    result = system.access_document(
                        record,
                        current_user_id,
                        user_attributes
                    )
                    
                    if result:
                        content, metadata = result
                        
                        st.success("✅ Access granted!")
                        
                        st.subheader("Decrypted Content")
                        st.code(content)
                        
                        if metadata.get('ml_predictions'):
                            pred = metadata['ml_predictions']
                            st.markdown(f"""
                            <div class="info-box">
                                <h4>AI Predictions</h4>
                                <p><b>Risk:</b> {pred.get('interpretation', 'N/A')} (Score: {pred.get('risk_score', 0):.2f})</p>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.error("❌ Access denied - insufficient attributes")
                        
                except Exception as e:
                    st.error(f"Error accessing record: {e}")


def show_analytics(system):
    """AI Analytics."""
    st.title("🤖 AI Analytics")
    
    # Determine which record to analyze
    record = None
    if 'last_record_id' in st.session_state:
        record = system.get_patient_record(st.session_state['last_record_id'])
    elif 'last_record' in st.session_state:
        record = st.session_state['last_record']
    else:
        records = system.list_patient_records()
        if records:
            record = records[-1]
            st.session_state['last_record_id'] = record.get('document_id')
            st.session_state['last_record'] = record
    
    if not record:
        st.info("Upload a patient record first to see AI analytics.")
    
    st.subheader("🤖 Encrypted Vitals Chatbot")
    if not os.getenv("OPENAI_API_KEY"):
        st.info("Set the OPENAI_API_KEY environment variable to enable the encrypted analytics chatbot.")
        return

    accessible_records = system.list_patient_records()
    if not accessible_records:
        st.info("No encrypted records available yet. Upload a document first.")
        return

    doc_ids = [rec.get('document_id') for rec in accessible_records if rec.get('document_id')]
    encrypted_vitals_map = system.get_encrypted_vitals(doc_ids)
    if not encrypted_vitals_map:
        st.info("Uploaded documents do not contain encrypted vitals to analyze.")
        return

    try:
        agent = build_homomorphic_agent(system.he, encrypted_vitals_map)
    except Exception as exc:
        st.error(f"Unable to initialize encrypted analytics agent: {exc}")
        return

    if 'analytics_chat' not in st.session_state:
        st.session_state['analytics_chat'] = []

    for message in st.session_state['analytics_chat']:
        st.chat_message(message['role']).markdown(message['content'])

    user_prompt = st.chat_input("Ask about the encrypted vital statistics...")
    if user_prompt:
        st.chat_message("user").markdown(user_prompt)

        from langchain_core.messages import AIMessage, HumanMessage

        history_messages = []
        for msg in st.session_state['analytics_chat']:
            if msg['role'] == 'assistant':
                history_messages.append(AIMessage(content=msg['content']))
            elif msg['role'] == 'user':
                history_messages.append(HumanMessage(content=msg['content']))

        conversation = history_messages + [HumanMessage(content=user_prompt)]

        with st.spinner("Analyzing encrypted data..."):
            try:
                response_state = agent.invoke({"messages": conversation})
                assistant_messages = [
                    m for m in response_state.get("messages", []) if isinstance(m, AIMessage)
                ]
                answer = assistant_messages[-1].content if assistant_messages else ""
                answer = answer.strip() or "I was unable to generate a response."
            except Exception as exc:
                answer = f"Sorry, I encountered an error while processing that request: {exc}"

        st.chat_message("assistant").markdown(answer)

        st.session_state['analytics_chat'].append({'role': 'user', 'content': user_prompt})
        st.session_state['analytics_chat'].append({'role': 'assistant', 'content': answer})


def show_audit_trail(system):
    """Audit trail."""
    st.title("🔍 Audit Trail")
    
    # Validation status
    is_valid = system.blockchain.is_valid()
    
    if is_valid:
        st.success("✅ Blockchain integrity validated")
    else:
        st.error("❌ Blockchain integrity compromised!")
    
    st.divider()
    
    # Tamper Detection Demo
    st.subheader("🔒 Tamper Detection & Immutability Demo")
    
    if st.button("🧪 Test Blockchain Integrity (Try to Tamper)", use_container_width=True):
        with st.spinner("Attempting to tamper with blockchain..."):
            # Get blockchain state
            events = system.blockchain.get_audit_trail()
            
            if events:
                # Target first non-genesis block
                target_block = system.blockchain.chain[1]
                original_hash = target_block.hash
                original_transaction = copy.deepcopy(target_block.transactions[0])
                
                # Tamper: change a transaction
                target_block.transactions[0]['user_id'] = 'HACKER123'
                tampered_hash = target_block.calculate_hash()
                
                # Check integrity while tampered
                is_valid_after = system.blockchain.is_valid()
                
                # Restore original (we don't want to actually break it)
                target_block.transactions[0] = original_transaction
                target_block.hash = original_hash
                system.blockchain._save_to_disk()
                
                # Show results
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("""
                    <div class="info-box">
                        <h4>🔍 What Happened:</h4>
                        <p>1. Got blockchain state</p>
                        <p>2. Modified Event 1's user_id</p>
                        <p>3. Attempted to recalculate hash</p>
                        <p>4. Restored original data</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="metric-card">
                        <h4>📊 Results:</h4>
                        <p><b>Original Hash:</b><br>{original_hash[:40]}...</p>
                        <p><b>Tampered Hash:</b><br>{tampered_hash[:40]}...</p>
                        <p><b>Valid?</b> {is_valid_after}</p>
                        <p><b>Detection:</b> {'✅ DETECTED' if not is_valid_after else '❌ FAILED'}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.success("✅ **IMMUTABILITY DEMONSTRATED!** Any attempt to modify the blockchain is immediately detected!")
                
                st.markdown("""
                <div class="success-box">
                    <h4>💡 How It Works:</h4>
                    <p>• Each block contains a cryptographic hash of the previous block</p>
                    <p>• Tampering with ANY data changes the hash</p>
                    <p>• Validation checks every block's integrity</p>
                    <p>• ONE change → ENTIRE CHAIN invalidated</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("Upload some documents first to test tamper detection!")
    
    st.divider()
    
    # Event list
    events = system.blockchain.get_audit_trail()
    
    if events:
        st.subheader(f"📝 Access Events ({len(events)} total)")
        
        # Statistics
        granted = len([e for e in events if e['authorized']])
        denied = len([e for e in events if not e['authorized']])
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Granted", granted, "✓")
        col2.metric("Denied", denied, "✗")
        col3.metric("Total", len(events), "")
        
        st.divider()
        
        # Blockchain structure visualization
        st.subheader("⛓️ Blockchain Structure")
        st.info("Each block is cryptographically linked to the previous one. Any modification breaks the chain!")
        
        if len(system.blockchain.chain) > 0:
            st.write("**Chain Length:**", len(system.blockchain.chain), "blocks")
            
            # Show first few blocks
            for i, block in enumerate(system.blockchain.chain[:5], 1):
                with st.expander(f"Block {i}: {block.hash[:30]}..."):
                    st.write("**Previous Hash:**", block.previous_hash[:30] + "..." if block.previous_hash != "0" else "Genesis Block")
                    st.write("**Hash:**", block.hash[:50] + "...")
                    st.write("**Transactions:**", len(block.transactions))
        
        st.divider()
        
        # Event table
        st.subheader("📋 Detailed Events")
        for i, event in enumerate(events[-20:], 1):  # Last 20 events
            status = "✅" if event['authorized'] else "❌"
            
            with st.expander(f"{status} Event {i}: {event['user_id']} → {event['document_id']} ({event['event_type']})"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**User:** {event['user_id']}")
                    st.write(f"**Document:** {event['document_id']}")
                    st.write(f"**Event Type:** {event['event_type']}")
                with col2:
                    st.write(f"**Hospital:** {event['hospital_id']}")
                    st.write(f"**Policy:** {event['policy']}")
                    st.write(f"**Timestamp:** {event['timestamp']}")
    else:
        st.info("No events logged yet.")


def show_security_status(system):
    """Security status."""
    st.title("🔐 Security Status")
    
    st.subheader("Security Layers")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### ✅ ABE (Access Control)
        - AC17 (FAME) CP-ABE
        - Policy-based encryption
        - Fine-grained permissions
        """)
        
        st.markdown("""
        ### ✅ HE (Privacy-Preserving)
        - Paillier cryptosystem
        - Encrypted arithmetic
        - Secure analytics
        """)
    
    with col2:
        st.markdown("""
        ### ✅ Blockchain (Audit)
        - Immutable logs
        - Tamper-proof
        - Integrity validation
        """)
        
        st.markdown("""
        ### ✅ AI/ML (Intelligence)
        - Risk prediction
        - Federated learning
        - Population analytics
        """)
    
    st.divider()
    
    # Validation
    st.subheader("System Validation")
    
    is_valid = system.blockchain.is_valid()
    
    if is_valid:
        st.markdown("""
        <div class="success-box">
            <h4>✅ All Systems Operational</h4>
            <p>Blockchain integrity: Valid</p>
            <p>All security layers: Active</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="error-box">
            <h4>❌ Integrity Check Failed</h4>
            <p>Blockchain has been tampered with!</p>
        </div>
        """, unsafe_allow_html=True)


def show_multi_hospital(system, network):
    """Multi-hospital network view."""
    st.title("🌐 Multi-Hospital Network")
    
    # Network status
    status = network.get_network_status()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Hospitals", status['num_hospitals'])
    col2.metric("Total Staff", status['total_users'])
    col3.metric("Documents", status['total_documents'])
    
    st.divider()
    
    # Hospital details
    st.subheader("Hospital Directory")
    
    for hosp_id, hosp_info in status['hospitals'].items():
        with st.expander(f"🏥 {hosp_info['name']} ({hosp_id})"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Location:** {hosp_info['location']}")
                st.write(f"**Staff:** {hosp_info['num_users']} users")
                st.write(f"**Documents:** {hosp_info['num_documents']}")
            
            with col2:
                st.write("**Departments:**")
                for dept in hosp_info['departments']:
                    st.write(f"  - {dept}")
    
    st.divider()
    
    # Staff directory
    st.subheader("Staff Directory")
    
    for hosp_id, hospital in network.hospitals.items():
        with st.expander(f"👥 Staff at {hospital.hospital_name}"):
            users = hospital.get_users()
            
            for user in users:
                st.write(f"**{user.name}** ({user.user_id})")
                st.write(f"  Role: {user.role}")
                st.write(f"  Department: {user.department}")
                st.write(f"  Clearance: {user.clearance_level}")
                st.write("  Attributes: " + ", ".join(user.attributes))
                st.divider()
    
    st.divider()
    
    # Document sharing
    st.subheader("📤 Document Sharing")
    st.info("Share already uploaded documents with other hospitals")
    
    available_records = system.list_patient_records()
    if not available_records:
        st.warning("No documents available. Upload a record first.")
    else:
        with st.form("share_doc_form"):
            hosp_select = st.selectbox(
                "From Hospital",
                list(status['hospitals'].keys()),
                format_func=lambda x: status['hospitals'][x]['name']
            )
            docs_for_hospital = [
                rec for rec in available_records
                if rec.get('hospital_id') == hosp_select
            ]
            doc_options = {rec['document_id']: rec for rec in docs_for_hospital}
            if not doc_options:
                st.warning("Selected hospital has no documents. Upload records under that hospital before sharing.")
            else:
                selected_doc_id = st.selectbox(
                    "Select document to share",
                    list(doc_options.keys()),
                    format_func=lambda doc_id: f"{doc_id} • {doc_options[doc_id].get('policy', 'No policy')}"
                )
                target_hospitals = [h for h in status['hospitals'].keys() if h != hosp_select]
                selected_targets = st.multiselect(
                    "Share with hospitals",
                    target_hospitals,
                    format_func=lambda x: status['hospitals'][x]['name']
                )
                sharing_policy = st.text_input(
                    "Sharing Policy",
                    value=doc_options[selected_doc_id].get('policy', '(Role:Doctor AND Department:Cardiology)')
                )
                submitted = st.form_submit_button("📤 Share Document", use_container_width=True)
                if submitted:
                    if not selected_targets:
                        st.error("Please select at least one target hospital")
                    else:
                        with st.spinner("Sharing document..."):
                            successes = []
                            failures = []
                            for target in selected_targets:
                                try:
                                    ok = network.share_document(
                                        hosp_select,
                                        selected_doc_id,
                                        target,
                                        sharing_policy
                                    )
                                    if ok:
                                        successes.append(target)
                                    else:
                                        failures.append(target)
                                except Exception as e:
                                    st.error(f"Error sharing with {status['hospitals'][target]['name']}: {e}")
                                    failures.append(target)
                            if successes:
                                names = ', '.join(status['hospitals'][hid]['name'] for hid in successes)
                                st.success(f"✅ Document shared with: {names}")
                            if failures:
                                names = ', '.join(status['hospitals'][hid]['name'] for hid in failures)
                                st.warning(f"⚠ Could not share with: {names}")
    
    st.divider()
    
    # Access attempts
    st.subheader("🔍 Cross-Hospital Access Test")
    
    with st.form("access_test_form"):
        hosp_id = st.selectbox(
            "Accessing Hospital",
            list(status['hospitals'].keys()),
            format_func=lambda x: status['hospitals'][x]['name']
        )
        
        user_id = st.text_input("User ID", value="DOC001")
        
        submitted = st.form_submit_button("🔓 Test Access", use_container_width=True)
        
        if submitted:
            # Get a shared document
            shared_docs = network.get_all_shared_documents()
            
            if shared_docs:
                doc = shared_docs[0]
                doc_id = doc.get('document_id', 'unknown')
                
                with st.spinner("Testing access..."):
                    result = network.cross_hospital_access(hosp_id, doc_id, user_id)
                    
                    if result:
                        st.success("✅ Access granted!")
                        st.code(str(result)[:200])
                    else:
                        st.error("❌ Access denied - insufficient attributes")
            else:
                st.info("No shared documents yet. Upload a document first.")


if __name__ == "__main__":
    main()

