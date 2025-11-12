# Quick Start Guide

Get started with KERI Honey Producer POC in 5 minutes!

## Installation

```bash
# 1. Clone the repository
git clone <repository-url>
cd KERI-POC

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Run the Demo

See the complete workflow in action:

```bash
python examples/demo_full_workflow.py
```

This will:
- Create a producer identity
- Issue credentials for 3 honey batches
- Verify all credentials
- Demonstrate key rotation
- Issue a quality certification

## Basic Usage

### 1. Create Your Producer Identity

```bash
python examples/create_producer.py \
  --name "Your Farm Name" \
  --location "Your Location"
```

This creates your KERI identity and saves it to `identities/`.

### 2. Issue a Batch Credential

```bash
python examples/issue_batch_credential.py \
  --producer-file identities/your_farm_*.json \
  --batch-id "BATCH-001" \
  --honey-type "Wildflower" \
  --harvest-date "2024-03-15" \
  --quantity 50 \
  --unit kg
```

This issues a verifiable credential and saves it to `credentials/`.

### 3. Verify a Credential

```bash
python examples/verify_credential.py --batch-id "BATCH-001"
```

This verifies the credential's authenticity and validity.

## What's Next?

- Read the [full documentation](README.md)
- Explore the [detailed workflow guide](docs/WORKFLOW.md)
- Check out the [sample data](data/sample_batch_data.json)
- Run the [test suite](tests/test_basic_flow.py):
  ```bash
  python tests/test_basic_flow.py
  ```

## Key Concepts

- **AID**: Autonomous Identifier - your decentralized identity
- **KEL**: Key Event Log - immutable history of your identity
- **VC**: Verifiable Credential - cryptographically signed batch data
- **Proof**: Digital signature that proves authenticity

## Need Help?

- Check the logs in `logs/` directory
- Review `docs/WORKFLOW.md` for detailed instructions
- Open an issue on GitHub

---

**Ready to dive deeper?** Check out [README.md](README.md) for the full documentation!
