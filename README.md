# KERI Honey Producer - Proof of Concept

## Overview

This proof of concept demonstrates how a small honey producer can leverage **KERI (Key Event Receipt Infrastructure)** to establish verifiable digital identity and issue tamper-proof credentials for their honey products. This enables transparent supply chain tracking and builds consumer trust through cryptographically verifiable product provenance.

## Use Case: Small Honey Producer

### The Challenge
Small honey producers face several challenges:
- Difficulty proving authenticity and origin of their honey
- Lack of trust mechanisms with retailers and consumers
- No standardized way to share certifications (organic, quality tests, etc.)
- Vulnerable to counterfeiting and fraud
- Limited access to expensive centralized certification systems

### The KERI Solution
KERI provides a **decentralized, self-sovereign identity system** that enables:
- **Autonomous Identity**: Producer creates and controls their own decentralized identifier (AID)
- **Verifiable Credentials**: Issue cryptographically signed credentials for honey batches
- **Zero Trust Architecture**: No dependency on centralized authorities
- **Tamper-Proof**: All credentials are anchored in an immutable key event log
- **Portable**: Credentials can be verified by anyone, anywhere

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Honey Producer                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         KERI Identity (AID)                          │  │
│  │  - Autonomous Identifier                             │  │
│  │  - Key Event Log (KEL)                               │  │
│  │  - Signing Keys (rotating for security)              │  │
│  └──────────────────────────────────────────────────────┘  │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │     Verifiable Credentials (VCs)                     │  │
│  │  - Honey Batch Credentials                           │  │
│  │  - Quality Certifications                            │  │
│  │  - Harvest Information                               │  │
│  │  - Lab Test Results                                  │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────────┐
        │    Verification by Third Parties    │
        │  - Retailers                        │
        │  - Consumers                        │
        │  - Regulators                       │
        └─────────────────────────────────────┘
```

## Features

### 1. Producer Identity Management
- Create and manage a KERI-based Autonomous Identifier (AID)
- Key rotation capabilities for enhanced security
- Export/import identity for backup and portability

### 2. Honey Batch Credential Issuance
- Issue verifiable credentials for each honey batch
- Include metadata: harvest date, location, hive ID, quantity
- Attach quality certifications and lab results
- Generate unique batch identifiers

### 3. Credential Verification
- Verify credential authenticity using KERI
- Check credential validity and expiration
- Validate issuer identity
- Ensure credential has not been revoked

## Project Structure

```
KERI-POC/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── setup.py                          # Package setup
├── src/
│   ├── __init__.py
│   ├── producer_identity.py          # Producer AID management
│   ├── credential_issuer.py          # Credential issuance logic
│   ├── credential_verifier.py        # Credential verification
│   └── utils.py                      # Utility functions
├── examples/
│   ├── create_producer.py            # Create producer identity
│   ├── issue_batch_credential.py     # Issue honey batch credential
│   └── verify_credential.py          # Verify credential
├── data/
│   └── sample_batch_data.json        # Example batch data
├── docs/
│   └── WORKFLOW.md                   # Detailed workflow guide
└── tests/
    └── test_basic_flow.py            # Basic tests
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Git

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd KERI-POC
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Create a Honey Producer Identity

```bash
python examples/create_producer.py \
  --name "Sweet Valley Honey Farm" \
  --location "Napa Valley, CA"
```

This creates a KERI AID for the producer and stores it locally.

### 2. Issue a Honey Batch Credential

```bash
python examples/issue_batch_credential.py \
  --batch-id "SVH-2024-001" \
  --harvest-date "2024-03-15" \
  --quantity "50kg" \
  --honey-type "Wildflower"
```

This issues a verifiable credential for a specific honey batch.

### 3. Verify a Credential

```bash
python examples/verify_credential.py \
  --credential-file "./credentials/SVH-2024-001.json"
```

This verifies the authenticity and validity of the credential.

## Use Case Scenarios

### Scenario 1: Organic Certification
A small producer harvests organic honey and needs to prove it to retailers:
1. Producer creates their KERI identity
2. Obtains organic certification from certifying body
3. Issues a credential linking their honey batch to the organic cert
4. Retailer verifies the credential before purchase

### Scenario 2: Direct-to-Consumer Sales
A producer sells honey at farmers markets:
1. Issues QR codes on honey jar labels
2. QR code links to verifiable credential
3. Consumers scan and verify authenticity
4. Builds trust and brand reputation

### Scenario 3: Multi-Party Supply Chain
Producer → Processor → Distributor → Retailer:
1. Producer issues initial batch credential
2. Each party in chain can verify the credential
3. Additional credentials can be added at each step
4. Complete provenance chain is maintained

## KERI Concepts Used

### Autonomous Identifier (AID)
- Self-certifying identifier that doesn't require a central authority
- Based on cryptographic key pairs
- Completely portable and under producer's control

### Key Event Log (KEL)
- Immutable, ordered log of key events
- Tracks key rotations and identifier state
- Provides non-repudiable history

### Verifiable Credentials (VCs)
- Digitally signed attestations
- Can be verified by anyone with the issuer's public key
- Cryptographically tamper-proof

### KERI Event Streaming (KERI Suite)
- Enables real-time event propagation
- Supports witnesses for enhanced security
- Allows for distributed verification

## Benefits for Small Producers

1. **Low Cost**: No fees for centralized authorities or intermediaries
2. **Full Control**: Producer owns and controls their digital identity
3. **Trust**: Cryptographic verification builds consumer confidence
4. **Portability**: Works across different platforms and systems
5. **Privacy**: Share only what's necessary; selective disclosure
6. **Anti-Counterfeiting**: Impossible to forge credentials
7. **Compliance**: Meet regulatory requirements with verifiable records

## Security Features

- **Key Rotation**: Regular key updates without changing identifier
- **Multi-Signature**: Support for multi-party approval
- **Witness Network**: Distributed witnesses prevent single points of failure
- **Revocation**: Ability to revoke compromised credentials
- **Threshold Signatures**: Enhanced security for critical operations

## Future Enhancements

- Integration with IoT sensors (temperature, humidity in hives)
- Mobile app for on-the-go credential issuance
- Blockchain anchoring for additional immutability
- Integration with existing supply chain systems
- Support for credential delegation
- Advanced privacy features (zero-knowledge proofs)

## Contributing

This is a proof of concept for educational and demonstration purposes. Contributions and feedback are welcome!

## Resources

- [KERI Specification](https://github.com/trustoverip/tswg-keri-specification)
- [keripy - Python KERI Implementation](https://github.com/WebOfTrust/keripy)
- [KERI Community](https://github.com/WebOfTrust)
- [Trust Over IP Foundation](https://trustoverip.org/)

## License

MIT License - See LICENSE file for details

## Support

For questions or issues, please open a GitHub issue or contact the development team.

---

**Proof of Concept Status**: This is a demonstration project to showcase KERI capabilities. For production use, additional security hardening and testing are required.
