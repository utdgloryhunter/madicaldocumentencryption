# 🏥 Secure Hospital Communication System

A comprehensive, multi-layered secure healthcare data management platform that integrates **Attribute-Based Encryption (ABE)**, **Homomorphic Encryption (HE)**, **Blockchain**, and **AI/ML** for privacy-preserving, auditable, and intelligent medical record management.

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Guide](#usage-guide)
- [Security Layers](#security-layers)
- [Performance Metrics](#performance-metrics)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Documentation](#documentation)
- [License](#license)

## 🎯 Overview

This system provides a secure, intelligent platform for managing and sharing medical records across multiple hospitals while maintaining:

- **🔐 Fine-grained Access Control**: Policy-based encryption ensures only authorized personnel can access specific documents
- **🔒 Privacy-Preserving Analytics**: Compute statistics on encrypted data without exposing individual patient information
- **⛓️ Immutable Audit Trail**: Blockchain-based logging of all access events with tamper detection
- **🤖 AI-Powered Risk Assessment**: Real-time disease risk prediction based on patient vitals

### Use Cases

- Multi-hospital medical record sharing
- Privacy-preserving population health analytics
- Compliant audit logging for healthcare systems
- Real-time patient risk assessment
- Secure document access management

## ✨ Key Features

### 🔐 Attribute-Based Encryption (ABE)
- **CP-ABE (AC17 FAME Scheme)**: Ciphertext-Policy Attribute-Based Encryption
- **Fine-grained Policies**: Control access based on roles, departments, clearance levels
- **Hybrid Encryption**: ABE encrypts AES keys, AES-GCM encrypts document content
- **Multi-Hospital Support**: Hospital-specific access controls
- **Docker Microservice**: Isolated Python 2 service for Charm-Crypto compatibility

### 🔒 Homomorphic Encryption (HE)
- **Paillier Cryptosystem**: Additive homomorphic encryption (3072-bit keys)
- **Encrypted Analytics**: Sum, average, and count operations on encrypted vitals
- **Key Persistence**: Persistent keys ensure encrypted data remains accessible across sessions
- **LangChain Integration**: Natural language interface for homomorphic queries

### ⛓️ Blockchain Audit Trail
- **Proof-of-Work**: SHA-256 based blockchain with configurable difficulty
- **Immutable Logging**: All access events are permanently recorded
- **Tamper Detection**: Automatic integrity validation detects any modifications
- **Persistent Storage**: Blockchain state saved to disk for reliability

### 🤖 AI/ML Risk Assessment
- **Random Forest Classifier**: 200 trees, trained on 30-day aggregated features
- **Real-time Inference**: Risk prediction on single records with clinical amplification
- **Risk Interpretation**: Healthy, Low Risk, Borderline, High Risk, Critical
- **Feature Engineering**: 49 features extracted from vital signs (mean, std, min, max, trend, last)

### 🖥️ Web Interface
- **Streamlit Dashboard**: Interactive web interface for all operations
- **User Authentication**: Role-based login system
- **Document Upload**: Automatic vital sign extraction from clinical documents
- **Multi-Hospital Network**: Share documents across hospital networks
- **AI Analytics Chatbot**: Natural language queries on encrypted data

## 🏗️ Architecture

### Four-Layer Security Model

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                        │
│  (User Authentication, Document Upload, Analytics, Audit)    │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌───────▼────────┐  ┌───────▼────────┐
│   ABE Layer    │  │   HE Layer     │  │  Blockchain    │
│  (WHO can      │  │  (WHAT can be  │  │  (WHEN events  │
│   access)      │  │   computed)    │  │   happened)    │
└────────────────┘  └────────────────┘  └────────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │   AI/ML Layer  │
                    │  (HOW to       │
                    │   analyze)     │
                    └────────────────┘
```

### Component Overview

1. **ABE Service (Docker)**: Python 2 Flask microservice running AC17 CP-ABE
2. **HE Wrapper**: Paillier encryption for homomorphic operations
3. **Blockchain**: Proof-of-work blockchain for audit logging
4. **ML Analyzer**: Random Forest classifier for risk prediction
5. **LangChain Agent**: Homomorphic analytics chatbot
6. **Streamlit UI**: Web interface for all operations

## 🚀 Installation

### Prerequisites

- **Docker Desktop** (for ABE microservice)
- **Python 3.8+**
- **OpenAI API Key** (for LangChain chatbot - optional)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd Hospital-Comms

# Start the ABE microservice
docker compose up -d

# Verify ABE service is running
curl http://localhost:8080/health
```

### Option 2: Local Installation

```bash
# Clone the repository
git clone <repository-url>
cd Hospital-Comms

# Install Python dependencies
pip install -r requirements.txt

# Note: ABE service requires Docker for Charm-Crypto compatibility
# The ABE library uses Python 2, which is containerized
```

## 🎮 Quick Start

### 1. Start ABE Service

```bash
# Start Docker container
docker compose up -d

# Check service status
docker ps
```

### 2. Configure Environment (Optional)

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

This enables the LangChain chatbot for homomorphic analytics.

### 3. Launch Web Interface

```bash
streamlit run streamlit_app.py
```

The application will open at `http://localhost:8501`

### 4. Login

Use demo credentials:

- **Doctor**: `DOC001` / `doctor123`
- **Nurse**: `NUR001` / `nurse123`
- **Admin**: `ADM001` / `admin123`

### 5. Upload a Document

1. Navigate to **Upload Records**
2. Upload a patient file from `sample_files/` (e.g., `patient_healthy.txt`)
3. Select access policy (role and department)
4. Click **Encrypt & Upload**

The system will:
- Extract vital signs from the document
- Encrypt the document with ABE
- Encrypt vitals with HE
- Generate AI risk assessment
- Log the event to blockchain

## 📖 Usage Guide

### Uploading Patient Records

```python
from src.encryption.complete_secure_system import CompleteSecureSystem

# Initialize system
system = CompleteSecureSystem("HOSP001")

# Upload record
record = system.upload_patient_record(
    document_content="Patient: John Doe\nAge: 45\n...",
    policy="(Role:Doctor AND Department:Cardiology)",
    uploader_id="DOC001",
    vitals={
        'age': 45,
        'systolic_bp': 145,
        'heart_rate': 88,
        'temperature': 98.6,
        'oxygen_saturation': 97
    }
)
```

### Accessing Documents

```python
# Access document with user attributes
content, result = system.access_document(
    record,
    user_id="DOC001",
    user_attributes=["Role:Doctor", "Department:Cardiology", "Hospital:HOSP001"]
)

# Decrypted content and AI predictions
print(content)  # Document plaintext
print(result['ml_predictions'])  # Risk assessment
```

### Homomorphic Analytics

```python
# Get encrypted vitals
encrypted_vitals = system.get_encrypted_vitals([doc_id1, doc_id2])

# Build LangChain agent
from src.ai.homomorphic_agent import build_homomorphic_agent
agent = build_homomorphic_agent(system.he, encrypted_vitals)

# Query encrypted data
response = agent.invoke({"messages": [HumanMessage(content="What's the average heart rate?")]})
```

### Blockchain Audit Trail

```python
# Get all audit events
events = system.blockchain.get_audit_trail()

# Validate blockchain integrity
is_valid = system.blockchain.is_valid()

# Print audit report
system.blockchain.print_audit_trail()
```

## 🔒 Security Layers

### 1. Attribute-Based Encryption (ABE)

**Purpose**: Control WHO can access documents

**Implementation**:
- **Scheme**: AC17 (FAME) CP-ABE
- **Library**: Charm-Crypto (Python 2, Dockerized)
- **Policy Format**: `(Role:Doctor AND Department:Cardiology) OR Role:Admin`
- **Hybrid Encryption**: ABE encrypts AES key, AES-GCM encrypts content

**Example Policy**:
```
(Role:Doctor AND (Department:Cardiology OR Department:Emergency)) AND Hospital:HOSP001
```

**How It Works**:
1. Document is encrypted with a policy
2. Users have attributes (Role, Department, Hospital, Clearance)
3. Decryption succeeds only if user attributes satisfy the policy
4. All access attempts are logged to blockchain

### 2. Homomorphic Encryption (HE)

**Purpose**: Compute WHAT can be calculated on encrypted data

**Implementation**:
- **Scheme**: Paillier Cryptosystem
- **Key Size**: 3072 bits
- **Operations**: Addition, scalar multiplication, sum, average
- **Key Persistence**: Keys stored in `data/<hospital>/he_keys.json`

**Mathematical Foundation**:
- **Encryption**: `E(m) = g^m * r^n mod n^2`
- **Decryption**: `m = L(c^λ mod n^2) * μ mod n`
- **Homomorphic Addition**: `E(a) + E(b) = E(a + b)`

**How It Works**:
1. Vital signs are encrypted with Paillier
2. Homomorphic operations compute aggregates (sum, average)
3. Only the final aggregate is decrypted
4. Individual patient data remains encrypted

### 3. Blockchain Audit Trail

**Purpose**: Record WHEN events happened (immutably)

**Implementation**:
- **Algorithm**: Proof-of-Work (SHA-256)
- **Difficulty**: 2 leading zeros (configurable)
- **Storage**: `data/<hospital>/blockchain.json`
- **Validation**: Automatic integrity checks

**Block Structure**:
```python
{
    "transactions": [{"event_type": "upload", "user_id": "DOC001", ...}],
    "previous_hash": "0x...",
    "timestamp": "2024-11-09T10:30:00",
    "nonce": 12345,
    "hash": "0x..."
}
```

**Tamper Detection**:
- Each block contains hash of previous block
- Modifying any data changes the hash
- `is_valid()` checks all blocks for integrity
- One change invalidates the entire chain

**Demo**: The Streamlit UI includes a "Test Blockchain Integrity" button that:
1. Modifies a transaction in memory
2. Recalculates the hash
3. Detects the tampering via `is_valid()`
4. Restores the original data

### 4. AI/ML Risk Assessment

**Purpose**: Provide HOW to analyze data intelligently

**Implementation**:
- **Model**: Random Forest Classifier (200 trees, max depth 15)
- **Features**: 49 features from 30-day aggregated vitals
- **Training**: 70/30 stratified split
- **Performance**: 100% accuracy on synthetic dataset

**Risk Levels**:
- **Healthy**: Risk score < 0.1
- **Low Risk**: Risk score 0.1 - 0.3
- **Borderline**: Risk score 0.3 - 0.5
- **High Risk**: Risk score 0.5 - 0.8
- **Critical**: Risk score > 0.8

**Hybrid Amplification**:
- Raw ML scores (0.00-0.185) are amplified based on clinical indicators
- Medication adherence, symptom severity, oxygen saturation, temperature
- Provides realistic risk differentiation for single-record inference

## 📊 Performance Metrics

### Machine Learning

| Metric | Value |
|--------|-------|
| Training Accuracy | 100% |
| Test Accuracy | 100% |
| Weighted Precision | 1.00 |
| Weighted Recall | 1.00 |
| F1-score | 1.00 |
| ROC AUC | 1.00 |
| Training Time | ~7.4 seconds |
| Inference Time | ~3 ms per record |

**Note**: Perfect metrics are due to synthetic dataset. Real-world performance will vary.

### ABE Layer

| Metric | Value |
|--------|-------|
| Mean Upload Latency | 18.65 s |
| Median Upload Latency | 18.58 s |
| Mean Decrypt Latency | 0.113 s |
| Policy Coverage | 3 unique policies |
| Access Success Rate | 70% (7 granted / 3 denied) |

### HE Layer

| Metric | Value |
|--------|-------|
| Mean Aggregation Latency | 0.476 s |
| Median Aggregation Latency | 0.461 s |
| Encrypted Vital Coverage | 6 documents |
| Key Persistence | 100% (persisted to disk) |

### Blockchain

| Metric | Value |
|--------|-------|
| Block Generation Time | < 1 second |
| Validation Time | < 0.1 seconds |
| Tamper Detection | 100% (all modifications detected) |
| Persistence | 100% (saved to disk) |

## 📁 Project Structure

```
Hospital-Comms/
├── abe_library/              # ABE implementation (FAME, AC17)
│   └── ABE/
│       ├── ac17/            # AC17 CP-ABE scheme
│       └── msp/             # Monotone Span Program
├── abe_service/              # ABE microservice (Docker)
│   └── app.py               # Flask API (Python 2)
├── src/
│   ├── encryption/          # Encryption layers
│   │   ├── abe_client.py   # ABE HTTP client
│   │   ├── he_wrapper.py   # Paillier HE wrapper
│   │   └── complete_secure_system.py  # Complete 4-layer system
│   ├── blockchain/          # Blockchain audit trail
│   │   └── simple_blockchain.py
│   ├── ai/                  # AI/ML components
│   │   ├── encrypted_ml.py  # ML risk prediction
│   │   ├── homomorphic_agent.py  # LangChain chatbot
│   │   └── model_trainer.py  # Model training script
│   ├── hospital/            # Hospital network
│   │   ├── auth.py          # User authentication
│   │   └── network.py       # Multi-hospital network
│   └── utils/               # Utilities
│       └── document_parser.py  # Vital sign extraction
├── data/                    # Persistent data
│   ├── HOSP001/            # Hospital 1 data
│   │   ├── blockchain.json  # Blockchain state
│   │   ├── he_keys.json     # Paillier keys
│   │   └── records.json     # Encrypted records
│   └── auth/               # User authentication
│       └── users.json
├── models/                  # ML models
│   ├── random_forest_risk_model.pkl
│   └── scaler.pkl
├── reports/                 # Performance reports
│   ├── figures/            # Graphs and charts
│   └── metrics/            # Performance metrics
├── sample_files/            # Sample patient records
├── docs/                    # Documentation
│   ├── results_discussion.md
│   └── system_workflow.mmd
├── docker-compose.yml       # Docker orchestration
├── Dockerfile              # ABE service container
├── requirements.txt        # Python dependencies
├── streamlit_app.py        # Web interface
└── README.md              # This file
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# OpenAI API Key (for LangChain chatbot)
OPENAI_API_KEY=your_api_key_here
```

### Docker Configuration

The ABE service runs on port `8080` by default. To change this, modify `docker-compose.yml`:

```yaml
services:
  abe_service:
    ports:
      - "8080:8080"  # Change port mapping here
```

### Hospital Configuration

Hospitals are configured in `src/hospital/network.py`:

```python
STANDARD_DEPARTMENTS = [
    "Cardiology",
    "Neurology",
    "Surgery",
    "Oncology"
]
```

### Blockchain Configuration

Blockchain difficulty can be adjusted in `src/blockchain/simple_blockchain.py`:

```python
self.difficulty = 2  # Number of leading zeros required
```

## 🐛 Troubleshooting

### ABE Service Not Running

**Error**: `HTTPConnectionPool(host='localhost', port=8080): Max retries exceeded`

**Solution**:
```bash
# Start Docker container
docker compose up -d

# Check service status
docker ps
curl http://localhost:8080/health
```

### Overflow Error in HE

**Error**: `Overflow detected in decrypted number`

**Solution**: This occurs when encrypted vitals were created with a different Paillier key. The system automatically filters incompatible ciphertexts. To fix:
1. Ensure HE keys are persisted: `data/<hospital>/he_keys.json`
2. Re-upload documents if keys were regenerated

### Access Denied Despite Correct Attributes

**Error**: `Access denied - insufficient attributes`

**Solution**:
1. Verify user attributes match policy requirements
2. Check that policy includes `Hospital:<hospital_id>`
3. Ensure ABE service has been restarted (keys may have been regenerated)
4. Re-encrypt records: Use `system.re_encrypt_all_records()`

### LangChain Chatbot Not Working

**Error**: `openai.OpenAIError: The api_key client option must be set`

**Solution**:
1. Create `.env` file with `OPENAI_API_KEY=your_key`
2. Ensure `python-dotenv` is installed: `pip install python-dotenv`
3. Restart Streamlit application

### Blockchain Validation Fails

**Error**: `Blockchain integrity compromised!`

**Solution**:
1. Check if blockchain file was manually edited
2. Restore from backup if available
3. Re-initialize blockchain (data will be lost)

## 📚 Documentation

### Core Documentation

- **`docs/results_discussion.md`**: Performance metrics and evaluation
- **`docs/system_workflow.mmd`**: System workflow diagram
- **`docs/user_directory.md`**: User management guide

### Code Documentation

- **`src/encryption/complete_secure_system.py`**: Complete system implementation
- **`src/blockchain/simple_blockchain.py`**: Blockchain implementation
- **`src/ai/encrypted_ml.py`**: ML risk prediction
- **`src/ai/homomorphic_agent.py`**: LangChain chatbot

### API Documentation

- **ABE Service**: `http://localhost:8080/health`
  - `POST /setup`: Initialize ABE keys
  - `POST /keygen`: Generate user key
  - `POST /encrypt`: Encrypt document
  - `POST /decrypt`: Decrypt document

## 🔬 Tamper Detection Demo

The system includes a blockchain tamper detection demo accessible from the **Audit Trail** page in the Streamlit UI.

### How It Works

1. **Get Blockchain State**: Retrieves the current blockchain from memory
2. **Modify Transaction**: Changes a transaction in block 1 (e.g., `user_id` → `HACKER123`)
3. **Recalculate Hash**: Forces the block to recompute its hash
4. **Validate Integrity**: Calls `is_valid()` which returns `False` because:
   - The modified block's hash no longer matches the stored hash
   - The next block's `previous_hash` no longer matches the modified block's hash
5. **Restore Original**: Restores the original transaction and hash to prevent permanent damage

### Code Location

- **UI Demo**: `streamlit_app.py` → `show_audit_trail()` function (lines ~690-760)
- **Blockchain Logic**: `src/blockchain/simple_blockchain.py`
  - `Block.calculate_hash()`: Computes SHA-256 hash of block
  - `AuditBlockchain.is_valid()`: Validates entire chain integrity

### Key Concepts

- **Cryptographic Hashing**: Each block's hash depends on all its data
- **Chain Linking**: Each block contains the hash of the previous block
- **Immutable Log**: Any modification breaks the chain
- **Automatic Detection**: `is_valid()` detects tampering immediately

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **Charm-Crypto**: ABE library (AC17 FAME scheme)
- **phe**: Paillier Homomorphic Encryption library
- **LangChain**: LLM orchestration framework
- **Streamlit**: Web application framework
- **Scikit-learn**: Machine learning library

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**⚠️ Disclaimer**: This is a demonstration system for educational purposes. For production use, additional security hardening, key management, and compliance measures are required.
