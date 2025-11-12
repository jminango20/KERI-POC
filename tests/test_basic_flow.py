"""
Basic Flow Tests for KERI Honey Producer POC

These tests demonstrate the basic workflow:
1. Create producer identity
2. Issue credentials
3. Verify credentials
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from honey_producer import ProducerIdentity, CredentialIssuer, CredentialVerifier


def test_create_producer_identity():
    """Test creating a producer identity."""
    producer = ProducerIdentity(
        name="Test Honey Farm",
        metadata={"location": "Test Location"}
    )

    aid = producer.create_identity()

    assert aid is not None
    assert aid.startswith("AID:")
    assert len(producer.kel) == 1
    assert producer.current_keys["public"] is not None
    assert producer.next_keys["public"] is not None


def test_issue_batch_credential():
    """Test issuing a batch credential."""
    # Create producer
    producer = ProducerIdentity(name="Test Farm")
    producer.create_identity()

    # Create issuer
    issuer = CredentialIssuer(producer)

    # Issue credential
    credential = issuer.issue_batch_credential(
        batch_id="TEST-001",
        honey_type="Wildflower",
        harvest_date="2024-03-15",
        quantity=50.0,
        quantity_unit="kg"
    )

    assert credential is not None
    assert credential["credentialSubject"]["batchId"] == "TEST-001"
    assert credential["credentialSubject"]["honeyType"] == "Wildflower"
    assert "proof" in credential
    assert "signature" in credential["proof"]


def test_verify_credential():
    """Test verifying a credential."""
    # Create producer and issue credential
    producer = ProducerIdentity(name="Test Farm")
    producer.create_identity()

    issuer = CredentialIssuer(producer)
    credential = issuer.issue_batch_credential(
        batch_id="TEST-002",
        honey_type="Clover",
        harvest_date="2024-04-01",
        quantity=75.0
    )

    # Verify credential
    verifier = CredentialVerifier()
    is_valid, messages = verifier.verify_credential(credential)

    assert is_valid is True
    assert len(messages) > 0
    assert any("PASSED" in msg for msg in messages)


def test_key_rotation():
    """Test key rotation."""
    producer = ProducerIdentity(name="Test Farm")
    producer.create_identity()

    old_key = producer.current_keys["public"]
    rotation_event = producer.rotate_keys()
    new_key = producer.current_keys["public"]

    assert old_key != new_key
    assert len(producer.kel) == 2
    assert rotation_event["event_type"] == "rotation"


def test_full_workflow():
    """Test the complete workflow."""
    # 1. Create identity
    producer = ProducerIdentity(
        name="Integration Test Farm",
        metadata={"location": "Test Valley"}
    )
    aid = producer.create_identity()

    # 2. Issue credential
    issuer = CredentialIssuer(producer)
    credential = issuer.issue_batch_credential(
        batch_id="INT-TEST-001",
        honey_type="Orange Blossom",
        harvest_date="2024-05-01",
        quantity=100.0,
        location="Test Hives",
        hive_ids=["H-001", "H-002"],
        quality_metrics={"moisture_content": {"value": 17.0, "unit": "%"}},
    )

    # 3. Verify credential
    verifier = CredentialVerifier()
    is_valid, messages = verifier.verify_credential(credential)

    # 4. Extract batch info
    batch_info = verifier.extract_batch_info(credential)

    # Assertions
    assert aid is not None
    assert credential is not None
    assert is_valid is True
    assert batch_info["Batch ID"] == "INT-TEST-001"
    assert batch_info["Honey Type"] == "Orange Blossom"


def test_quality_certification():
    """Test issuing quality certification."""
    # Create producer
    producer = ProducerIdentity(name="Test Farm")
    producer.create_identity()

    # Issue batch credential first
    issuer = CredentialIssuer(producer)
    batch_credential = issuer.issue_batch_credential(
        batch_id="QUAL-TEST-001",
        honey_type="Wildflower",
        harvest_date="2024-06-01",
        quantity=50.0
    )

    # Issue quality certification
    cert = issuer.issue_quality_certification(
        batch_id="QUAL-TEST-001",
        certification_type="Lab Analysis",
        certifying_body="Test Lab",
        certification_date="2024-06-02",
        test_results={"pesticide": "Not Detected"}
    )

    assert cert is not None
    assert cert["credentialSubject"]["batchId"] == "QUAL-TEST-001"
    assert cert["credentialSubject"]["certificationType"] == "Lab Analysis"


def test_content_hash_validation():
    """Test that content hash validation works."""
    producer = ProducerIdentity(name="Test Farm")
    producer.create_identity()

    issuer = CredentialIssuer(producer)
    credential = issuer.issue_batch_credential(
        batch_id="HASH-TEST-001",
        honey_type="Clover",
        harvest_date="2024-07-01",
        quantity=25.0
    )

    # Verify original credential
    verifier = CredentialVerifier()
    is_valid, messages = verifier.verify_credential(credential)
    assert is_valid is True

    # Tamper with credential
    credential["credentialSubject"]["quantity"]["value"] = 999.0

    # Verify tampered credential
    is_valid, messages = verifier.verify_credential(credential)
    assert is_valid is False
    assert any("hash" in msg.lower() for msg in messages)


if __name__ == "__main__":
    # Run tests manually
    print("Running tests...")

    test_create_producer_identity()
    print("✓ test_create_producer_identity")

    test_issue_batch_credential()
    print("✓ test_issue_batch_credential")

    test_verify_credential()
    print("✓ test_verify_credential")

    test_key_rotation()
    print("✓ test_key_rotation")

    test_full_workflow()
    print("✓ test_full_workflow")

    test_quality_certification()
    print("✓ test_quality_certification")

    test_content_hash_validation()
    print("✓ test_content_hash_validation")

    print("\nAll tests passed!")
