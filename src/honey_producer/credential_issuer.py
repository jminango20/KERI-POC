"""
Credential Issuer for Honey Batches

This module handles the issuance of verifiable credentials for honey batches
using KERI-based signatures.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from pathlib import Path
import uuid

from .producer_identity import ProducerIdentity
from .utils import (
    get_credentials_dir,
    save_json,
    format_timestamp,
    calculate_content_hash,
    Logger,
)


class CredentialIssuer:
    """
    Issues verifiable credentials for honey batches.

    Credentials are cryptographically signed by the producer's KERI identity.
    """

    SCHEMA_VERSION = "1.0.0"
    CREDENTIAL_TYPE = "HoneyBatchCredential"

    def __init__(self, producer: ProducerIdentity):
        """
        Initialize the credential issuer.

        Args:
            producer: ProducerIdentity instance
        """
        if not producer.aid:
            raise ValueError("Producer must have an active identity (AID)")

        self.producer = producer
        self.logger = Logger("credential_issuer")

    def issue_batch_credential(
        self,
        batch_id: str,
        honey_type: str,
        harvest_date: str,
        quantity: float,
        quantity_unit: str = "kg",
        location: Optional[str] = None,
        hive_ids: Optional[List[str]] = None,
        quality_metrics: Optional[Dict[str, Any]] = None,
        certifications: Optional[List[Dict[str, Any]]] = None,
        validity_days: int = 365,
        additional_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Issue a verifiable credential for a honey batch.

        Args:
            batch_id: Unique identifier for the batch
            honey_type: Type of honey (e.g., "Wildflower", "Clover")
            harvest_date: Date when honey was harvested (ISO format)
            quantity: Amount of honey in the batch
            quantity_unit: Unit of measurement (default: kg)
            location: Geographic location of harvest
            hive_ids: List of hive identifiers
            quality_metrics: Dictionary of quality test results
            certifications: List of certification documents
            validity_days: Number of days the credential is valid
            additional_data: Any additional metadata

        Returns:
            Complete verifiable credential
        """
        self.logger.info(f"Issuing credential for batch: {batch_id}")

        # Create credential subject (the honey batch data)
        credential_subject = self._create_credential_subject(
            batch_id=batch_id,
            honey_type=honey_type,
            harvest_date=harvest_date,
            quantity=quantity,
            quantity_unit=quantity_unit,
            location=location,
            hive_ids=hive_ids,
            quality_metrics=quality_metrics,
            certifications=certifications,
            additional_data=additional_data,
        )

        # Create credential metadata
        issuance_date = datetime.utcnow()
        expiration_date = issuance_date + timedelta(days=validity_days)

        credential = {
            "@context": [
                "https://www.w3.org/2018/credentials/v1",
                "https://w3id.org/traceability/v1",
            ],
            "id": f"urn:uuid:{uuid.uuid4()}",
            "type": ["VerifiableCredential", self.CREDENTIAL_TYPE],
            "issuer": {
                "id": self.producer.aid,
                "name": self.producer.name,
                "type": "HoneyProducer",
                "metadata": self.producer.metadata,
            },
            "issuanceDate": issuance_date.isoformat() + "Z",
            "expirationDate": expiration_date.isoformat() + "Z",
            "credentialSubject": credential_subject,
            "credentialSchema": {
                "id": f"https://example.com/schemas/honey-batch/{self.SCHEMA_VERSION}",
                "type": "JsonSchemaValidator2018",
                "version": self.SCHEMA_VERSION,
            },
        }

        # Calculate credential hash
        credential["contentHash"] = calculate_content_hash(credential)

        # Sign the credential with producer's KERI identity
        signature_info = self.producer.sign_data(credential)

        # Add proof section
        credential["proof"] = {
            "type": "Ed25519Signature2020",
            "created": format_timestamp(),
            "verificationMethod": f"{self.producer.aid}#key-1",
            "proofPurpose": "assertionMethod",
            "signature": signature_info["signature"],
            "signingKey": signature_info["signing_key"],
            "algorithm": signature_info["algorithm"],
        }

        # Save credential
        self._save_credential(credential, batch_id)

        self.logger.info(f"Credential issued successfully for batch: {batch_id}")

        return credential

    def _create_credential_subject(
        self,
        batch_id: str,
        honey_type: str,
        harvest_date: str,
        quantity: float,
        quantity_unit: str,
        location: Optional[str],
        hive_ids: Optional[List[str]],
        quality_metrics: Optional[Dict[str, Any]],
        certifications: Optional[List[Dict[str, Any]]],
        additional_data: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Create the credential subject containing honey batch information.

        Args:
            Various batch parameters

        Returns:
            Credential subject dictionary
        """
        subject = {
            "type": "HoneyBatch",
            "batchId": batch_id,
            "honeyType": honey_type,
            "harvestDate": harvest_date,
            "quantity": {
                "value": quantity,
                "unit": quantity_unit,
            },
        }

        if location:
            subject["harvestLocation"] = location

        if hive_ids:
            subject["hiveIds"] = hive_ids

        if quality_metrics:
            subject["qualityMetrics"] = quality_metrics

        if certifications:
            subject["certifications"] = certifications

        if additional_data:
            subject["additionalData"] = additional_data

        # Add timestamp
        subject["credentialCreatedAt"] = format_timestamp()

        return subject

    def _save_credential(self, credential: Dict[str, Any], batch_id: str) -> Path:
        """
        Save credential to file.

        Args:
            credential: The credential dictionary
            batch_id: Batch identifier for filename

        Returns:
            Path to saved credential
        """
        cred_dir = get_credentials_dir()
        safe_batch_id = batch_id.replace("/", "_").replace(" ", "_")
        filepath = cred_dir / f"{safe_batch_id}.json"

        save_json(credential, filepath)
        self.logger.info(f"Credential saved to: {filepath}")

        return filepath

    def issue_quality_certification(
        self,
        batch_id: str,
        certification_type: str,
        certifying_body: str,
        certification_date: str,
        test_results: Dict[str, Any],
        certificate_number: Optional[str] = None,
        validity_days: int = 365,
    ) -> Dict[str, Any]:
        """
        Issue a quality certification credential.

        Args:
            batch_id: Batch identifier
            certification_type: Type of certification (e.g., "Organic", "Lab Analysis")
            certifying_body: Name of certifying organization
            certification_date: Date of certification
            test_results: Dictionary of test results
            certificate_number: Optional certificate number
            validity_days: Validity period

        Returns:
            Quality certification credential
        """
        self.logger.info(
            f"Issuing {certification_type} certification for batch: {batch_id}"
        )

        issuance_date = datetime.utcnow()
        expiration_date = issuance_date + timedelta(days=validity_days)

        credential = {
            "@context": [
                "https://www.w3.org/2018/credentials/v1",
                "https://w3id.org/traceability/v1",
            ],
            "id": f"urn:uuid:{uuid.uuid4()}",
            "type": ["VerifiableCredential", "QualityCertificationCredential"],
            "issuer": {
                "id": self.producer.aid,
                "name": self.producer.name,
                "type": "HoneyProducer",
            },
            "issuanceDate": issuance_date.isoformat() + "Z",
            "expirationDate": expiration_date.isoformat() + "Z",
            "credentialSubject": {
                "type": "QualityCertification",
                "batchId": batch_id,
                "certificationType": certification_type,
                "certifyingBody": certifying_body,
                "certificationDate": certification_date,
                "certificateNumber": certificate_number,
                "testResults": test_results,
                "credentialCreatedAt": format_timestamp(),
            },
        }

        # Sign and add proof
        credential["contentHash"] = calculate_content_hash(credential)
        signature_info = self.producer.sign_data(credential)

        credential["proof"] = {
            "type": "Ed25519Signature2020",
            "created": format_timestamp(),
            "verificationMethod": f"{self.producer.aid}#key-1",
            "proofPurpose": "assertionMethod",
            "signature": signature_info["signature"],
        }

        # Save
        safe_batch_id = batch_id.replace("/", "_").replace(" ", "_")
        cred_dir = get_credentials_dir()
        filepath = cred_dir / f"{safe_batch_id}_quality_cert.json"
        save_json(credential, filepath)

        self.logger.info(f"Quality certification issued for batch: {batch_id}")

        return credential

    def create_batch_qr_data(self, credential: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create QR code data for a batch credential.

        This can be encoded in a QR code on product labels.

        Args:
            credential: The batch credential

        Returns:
            Dictionary suitable for QR encoding
        """
        batch_id = credential["credentialSubject"]["batchId"]

        qr_data = {
            "type": "HoneyBatchQR",
            "batchId": batch_id,
            "producer": {
                "aid": credential["issuer"]["id"],
                "name": credential["issuer"]["name"],
            },
            "honeyType": credential["credentialSubject"]["honeyType"],
            "harvestDate": credential["credentialSubject"]["harvestDate"],
            "credentialId": credential["id"],
            "verificationUrl": f"https://verify.example.com/credential/{credential['id']}",
            "credentialHash": credential["contentHash"],
        }

        return qr_data

    def revoke_credential(
        self,
        credential_id: str,
        reason: str
    ) -> Dict[str, Any]:
        """
        Create a revocation credential.

        Args:
            credential_id: ID of credential to revoke
            reason: Reason for revocation

        Returns:
            Revocation credential
        """
        self.logger.warning(f"Revoking credential: {credential_id}")

        revocation = {
            "@context": [
                "https://www.w3.org/2018/credentials/v1",
                "https://w3id.org/vc-revocation-list-2020/v1",
            ],
            "id": f"urn:uuid:{uuid.uuid4()}",
            "type": ["VerifiableCredential", "RevocationList2020Credential"],
            "issuer": {
                "id": self.producer.aid,
                "name": self.producer.name,
            },
            "issuanceDate": format_timestamp(),
            "credentialSubject": {
                "type": "RevocationList2020",
                "revokedCredential": credential_id,
                "revocationReason": reason,
                "revokedAt": format_timestamp(),
            },
        }

        # Sign
        signature_info = self.producer.sign_data(revocation)
        revocation["proof"] = {
            "type": "Ed25519Signature2020",
            "created": format_timestamp(),
            "signature": signature_info["signature"],
        }

        # Save revocation
        cred_dir = get_credentials_dir()
        revocations_dir = cred_dir / "revocations"
        revocations_dir.mkdir(exist_ok=True)

        filepath = revocations_dir / f"revocation_{credential_id.replace(':', '_')}.json"
        save_json(revocation, filepath)

        self.logger.info(f"Revocation credential created: {filepath}")

        return revocation
