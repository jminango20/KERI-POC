# KERI Honey Producer Workflow Guide

## Overview

This document provides a detailed workflow guide for using the KERI Honey Producer POC system. It covers all aspects from initial setup to issuing and verifying credentials.

## Table of Contents

1. [Setup and Installation](#setup-and-installation)
2. [Creating a Producer Identity](#creating-a-producer-identity)
3. [Issuing Batch Credentials](#issuing-batch-credentials)
4. [Verifying Credentials](#verifying-credentials)
5. [Advanced Features](#advanced-features)
6. [Security Best Practices](#security-best-practices)
7. [Troubleshooting](#troubleshooting)

---

## Setup and Installation

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd KERI-POC

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### Step 3: Verify Installation

```bash
# Run the full workflow demo
python examples/demo_full_workflow.py
```

---

## Creating a Producer Identity

### Basic Identity Creation

The first step is to create a KERI-based Autonomous Identifier (AID) for your honey producer business.

```bash
python examples/create_producer.py \
  --name "Your Farm Name" \
  --location "Your Location" \
  --contact "your@email.com" \
  --website "https://yourfarm.com"
```

### What Happens During Identity Creation

1. **Key Generation**: Two sets of Ed25519 key pairs are generated:
   - Current signing keys
   - Next keys (for rotation)

2. **Inception Event**: The first event in the Key Event Log (KEL) is created

3. **AID Generation**: A self-certifying identifier is derived from the inception event

4. **Export**: The identity is saved to `identities/<producer-name>.json`

### Understanding Your Identity

Your identity file contains:

```json
{
  "aid": "AID:XXXX...",          // Your autonomous identifier
  "name": "Your Farm Name",
  "metadata": { ... },
  "current_keys": {
    "public": "...",              // Current public key
    "algorithm": "Ed25519"
  },
  "next_keys": { ... },           // Keys for next rotation
  "kel": [ ... ]                  // Key Event Log
}
```

**IMPORTANT**: Keep this file secure! It contains your private keys.

---

## Issuing Batch Credentials

### Basic Batch Credential

Issue a credential for a honey batch:

```bash
python examples/issue_batch_credential.py \
  --producer-file identities/your_farm.json \
  --batch-id "FARM-2024-001" \
  --honey-type "Wildflower" \
  --harvest-date "2024-03-15" \
  --quantity 50 \
  --unit kg
```

### Complete Batch Credential with All Details

For a comprehensive credential including quality metrics and certifications:

```bash
python examples/issue_batch_credential.py \
  --producer-file identities/your_farm.json \
  --batch-id "FARM-2024-001" \
  --honey-type "Wildflower" \
  --harvest-date "2024-03-15" \
  --quantity 50 \
  --unit kg \
  --location "North Valley Apiaries" \
  --hive-ids "H-001,H-002,H-003" \
  --moisture 17.2 \
  --organic \
  --validity-days 365
```

### Credential Structure

The issued credential follows the W3C Verifiable Credentials standard:

```json
{
  "@context": [ ... ],
  "id": "urn:uuid:...",
  "type": ["VerifiableCredential", "HoneyBatchCredential"],
  "issuer": {
    "id": "AID:...",
    "name": "Your Farm Name"
  },
  "issuanceDate": "2024-03-15T...",
  "expirationDate": "2025-03-15T...",
  "credentialSubject": {
    "type": "HoneyBatch",
    "batchId": "FARM-2024-001",
    "honeyType": "Wildflower",
    "harvestDate": "2024-03-15",
    "quantity": { "value": 50, "unit": "kg" },
    ...
  },
  "proof": {
    "type": "Ed25519Signature2020",
    "signature": "...",
    ...
  }
}
```

### Using Sample Data

You can use the provided sample data:

```bash
# View sample data
cat data/sample_batch_data.json

# Use it as a reference for your own batches
```

---

## Verifying Credentials

### Verify by Batch ID

```bash
python examples/verify_credential.py --batch-id "FARM-2024-001"
```

### Verify by Credential File

```bash
python examples/verify_credential.py \
  --credential-file credentials/FARM-2024-001.json
```

### Skip Optional Checks

```bash
# Skip expiration check (useful for testing)
python examples/verify_credential.py \
  --batch-id "FARM-2024-001" \
  --skip-expiration

# Skip revocation check
python examples/verify_credential.py \
  --batch-id "FARM-2024-001" \
  --skip-revocation
```

### Verification Checks Performed

The verifier performs these checks:

1. **Structure Validation**: Ensures all required fields are present
2. **Content Hash**: Verifies the credential hasn't been tampered with
3. **Cryptographic Signature**: Validates the issuer's signature
4. **Expiration**: Checks if the credential is still valid
5. **Revocation**: Checks if the credential has been revoked
6. **Issuer Identity**: Verifies the issuer's AID

### Understanding Verification Results

**Success Output:**
```
✓✓✓ CREDENTIAL VERIFICATION PASSED ✓✓✓
✓ Credential structure is valid
✓ Content hash verified
✓ Cryptographic signature verified
✓ Valid until 2025-03-15 (320 days remaining)
✓ Not revoked
✓ Issuer identity verified
```

**Failure Output:**
```
❌❌❌ CREDENTIAL VERIFICATION FAILED ❌❌❌
✓ Credential structure is valid
❌ Content hash mismatch - credential may be tampered
...
```

---

## Advanced Features

### Key Rotation

Rotate your signing keys for enhanced security:

```python
from honey_producer import ProducerIdentity

# Load your identity
producer = ProducerIdentity.import_identity("identities/your_farm.json")

# Rotate keys
rotation_event = producer.rotate_keys()

# Export updated identity
producer.export_identity()
```

**When to Rotate Keys:**
- Regular intervals (e.g., every 6 months)
- After suspected key compromise
- Before important credential issuances

### Quality Certifications

Issue separate quality certification credentials:

```python
from honey_producer import CredentialIssuer, ProducerIdentity

producer = ProducerIdentity.import_identity("identities/your_farm.json")
issuer = CredentialIssuer(producer)

cert = issuer.issue_quality_certification(
    batch_id="FARM-2024-001",
    certification_type="Organic Certification",
    certifying_body="USDA Organic",
    certification_date="2024-03-20",
    test_results={
        "pesticide_residue": "Not Detected",
        "heavy_metals": "Within Safe Limits",
    },
    certificate_number="USDA-ORG-2024-001"
)
```

### QR Code Generation

Generate QR code data for product labels:

```python
qr_data = issuer.create_batch_qr_data(credential)

# Use with a QR code library:
import qrcode
qr = qrcode.make(json.dumps(qr_data))
qr.save("batch_qr.png")
```

### Credential Revocation

Revoke a credential if needed:

```python
revocation = issuer.revoke_credential(
    credential_id="urn:uuid:...",
    reason="Product recall - quality issue detected"
)
```

---

## Security Best Practices

### Identity Management

1. **Secure Storage**
   - Store identity files in encrypted storage
   - Use file permissions to restrict access (chmod 600)
   - Never commit identity files to version control

2. **Backup**
   - Keep multiple encrypted backups
   - Store backups in different physical locations
   - Test backup restoration regularly

3. **Access Control**
   - Limit who can access identity files
   - Use separate identities for different purposes
   - Implement audit logging

### Key Management

1. **Regular Rotation**
   - Rotate keys every 6-12 months
   - Rotate immediately if compromise suspected
   - Document rotation events

2. **Key Generation**
   - Use cryptographically secure random number generators
   - Generate keys on secure, offline systems when possible
   - Never reuse keys

### Credential Issuance

1. **Validation**
   - Verify all batch data before issuing credentials
   - Use quality checks and testing
   - Implement approval workflows

2. **Minimal Disclosure**
   - Only include necessary information
   - Consider privacy implications
   - Use separate credentials for different purposes

---

## Troubleshooting

### Common Issues

#### "Identity file not found"

```bash
# Check if file exists
ls identities/

# Use correct path
python examples/issue_batch_credential.py \
  --producer-file identities/your_actual_file.json
```

#### "Invalid credential structure"

This usually means a required field is missing. Check that your credential includes:
- @context
- id
- type
- issuer
- issuanceDate
- credentialSubject
- proof

#### "Content hash mismatch"

The credential has been modified after issuance. This indicates tampering or corruption.

#### "Signature verification failed"

Possible causes:
- Wrong public key
- Credential was modified
- Issuer identity changed

### Getting Help

1. Check the logs in `logs/` directory
2. Run with verbose logging: `LOG_LEVEL=DEBUG`
3. Review the sample files in `data/`
4. Open an issue on GitHub

---

## Production Deployment Considerations

### Before Going to Production

This is a POC implementation. For production:

1. **Use Real keripy Library**
   - Replace simplified crypto with actual keripy
   - Implement proper Ed25519 signing
   - Use KERI witness network

2. **Database Backend**
   - Store credentials in a database
   - Implement proper indexing
   - Add search capabilities

3. **API Service**
   - Build REST API for credential operations
   - Add authentication and authorization
   - Implement rate limiting

4. **Monitoring**
   - Add comprehensive logging
   - Implement alerting
   - Track key metrics

5. **Testing**
   - Write comprehensive test suite
   - Perform security audits
   - Load testing

6. **Compliance**
   - Ensure regulatory compliance
   - Implement data retention policies
   - Add privacy controls

---

## Next Steps

1. **Explore the Code**: Review the source in `src/honey_producer/`
2. **Run Tests**: `pytest tests/` (when tests are added)
3. **Customize**: Adapt the schema for your specific needs
4. **Integrate**: Connect with your existing systems
5. **Scale**: Consider production requirements

## Additional Resources

- [KERI Specification](https://github.com/trustoverip/tswg-keri-specification)
- [W3C Verifiable Credentials](https://www.w3.org/TR/vc-data-model/)
- [keripy Documentation](https://github.com/WebOfTrust/keripy)
