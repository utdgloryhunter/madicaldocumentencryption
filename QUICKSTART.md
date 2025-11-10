# Quick Start Guide

## Run Everything in 3 Steps

### Step 1: Start ABE Service
```bash
docker compose up -d
```

Wait ~30 seconds for the service to fully start.

### Step 2: Run Full Demo
```bash
PYTHONPATH=$(pwd)/src python src/examples/multilayer_demo.py
```

### Step 3: View Results
You'll see:
- ✅ ABE encryption/decryption working
- ✅ HE computation on encrypted data
- ✅ Access control working
- ✅ Privacy-preserving statistics

## Individual Demos

### ABE Only
```bash
PYTHONPATH=$(pwd)/src python src/examples/abe_client_demo.py
```

### HE Only
```bash
PYTHONPATH=$(pwd)/src python src/examples/he_demo.py
```

### Multi-Layer (ABE + HE)
```bash
PYTHONPATH=$(pwd)/src python src/examples/multilayer_demo.py
```

## What You'll See

✅ **Policy-based access control**: Only doctors in cardiology can decrypt  
✅ **Encrypted computation**: Average BP computed without decrypting individuals  
✅ **Privacy preserved**: Patient data stays encrypted during analytics  
✅ **True ABE**: AC17 (FAME) with bilinear pairings  

## Troubleshooting

**Port 8080 in use?**
```bash
docker compose down
```

**Service not responding?**
```bash
curl http://localhost:8080/health
# Should return: {"status":"ok"}
```

**Need logs?**
```bash
docker logs hospital-abe-demo --tail 100
```

## Architecture

- **ABE Service** (Docker): True AC17 CP-ABE
- **HE Wrapper** (Local): Paillier homomorphic encryption
- **Multi-Layer**: Combines both for secure hospital data

See `SUCCESS.md` for detailed results!


