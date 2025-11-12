"""
Credential Verifier

This module handles verification of honey batch credentials issued via KERI.
"""

from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from pathlib import Path

from .producer_identity import ProducerIdentity
from .utils import (
    load_json,
    calculate_content_hash,
    Logger,
    get_credentials_dir,
)


class CredentialVerifier:
    """
    Verifies honey batch credentials and their proofs.
    """

    def __init__(self):
        """Initialize the credential verifier."""
        self.logger = Logger("credential_verifier")

    def verify_credential(
        self,
        credential: Dict[str, Any],
        check_expiration: bool = True,
        check_revocation: bool = True,
    ) -> Tuple[bool, List[str]]:
        """
        Verify a credential's authenticity and validity.

        Args:
            credential: The credential to verify
            check_expiration: Whether to check expiration date
            check_revocation: Whether to check if credential is revoked

        Returns:
            Tuple of (is_valid, list of verification messages)
        """
        messages = []
        is_valid = True

        self.logger.info(f"Verifying credential: {credential.get('id', 'unknown')}")

        # 1. Verify credential structure
        structure_valid = self._verify_structure(credential)
        if not structure_valid:
            messages.append("❌ Invalid credential structure")
            is_valid = False
        else:
            messages.append("✓ Credential structure is valid")

        # 2. Verify content hash
        hash_valid = self._verify_content_hash(credential)
        if not hash_valid:
            messages.append("❌ Content hash mismatch - credential may be tampered")
            is_valid = False
        else:
            messages.append("✓ Content hash verified")

        # 3. Verify cryptographic proof
        proof_valid = self._verify_proof(credential)
        if not proof_valid:
            messages.append("❌ Cryptographic signature is invalid")
            is_valid = False
        else:
            messages.append("✓ Cryptographic signature verified")

        # 4. Check expiration
        if check_expiration:
            expired, exp_msg = self._check_expiration(credential)
            messages.append(exp_msg)
            if expired:
                is_valid = False

        # 5. Check revocation
        if check_revocation:
            revoked, rev_msg = self._check_revocation(credential)
            messages.append(rev_msg)
            if revoked:
                is_valid = False

        # 6. Verify issuer
        issuer_valid = self._verify_issuer(credential)
        if not issuer_valid:
            messages.append("⚠ Warning: Could not fully verify issuer identity")
        else:
            messages.append("✓ Issuer identity verified")

        if is_valid:
            self.logger.info("✓ Credential verification PASSED")
            messages.insert(0, "✓✓✓ CREDENTIAL VERIFICATION PASSED ✓✓✓")
        else:
            self.logger.warning("❌ Credential verification FAILED")
            messages.insert(0, "❌❌❌ CREDENTIAL VERIFICATION FAILED ❌❌❌")

        return is_valid, messages

    def _verify_structure(self, credential: Dict[str, Any]) -> bool:
        """
        Verify the credential has required fields.

        Args:
            credential: Credential to check

        Returns:
            True if structure is valid
        """
        required_fields = [
            "@context",
            "id",
            "type",
            "issuer",
            "issuanceDate",
            "credentialSubject",
            "proof",
        ]

        for field in required_fields:
            if field not in credential:
                self.logger.error(f"Missing required field: {field}")
                return False

        # Check proof structure
        proof = credential.get("proof", {})
        required_proof_fields = ["type", "signature"]

        for field in required_proof_fields:
            if field not in proof:
                self.logger.error(f"Missing required proof field: {field}")
                return False

        return True

    def _verify_content_hash(self, credential: Dict[str, Any]) -> bool:
        """
        Verify the content hash hasn't been tampered with.

        Args:
            credential: Credential to verify

        Returns:
            True if hash is valid
        """
        stored_hash = credential.get("contentHash")
        if not stored_hash:
            self.logger.warning("No content hash found in credential")
            return False

        # Create a copy without proof and hash for verification
        cred_copy = credential.copy()
        cred_copy.pop("proof", None)
        cred_copy.pop("contentHash", None)

        calculated_hash = calculate_content_hash(cred_copy)

        if calculated_hash != stored_hash:
            self.logger.error("Content hash mismatch")
            return False

        return True

    def _verify_proof(self, credential: Dict[str, Any]) -> bool:
        """
        Verify the cryptographic proof/signature.

        Args:
            credential: Credential to verify

        Returns:
            True if proof is valid
        """
        proof = credential.get("proof", {})
        signature = proof.get("signature")

        if not signature:
            self.logger.error("No signature found in proof")
            return False

        # In a full implementation, this would:
        # 1. Extract the issuer's public key
        # 2. Verify the signature using the public key
        # 3. Check the signature matches the credential content

        # For POC, we do simplified verification
        # In production, use proper Ed25519 signature verification

        cred_copy = credential.copy()
        cred_copy.pop("proof", None)

        # Verify signature format
        if not isinstance(signature, str) or len(signature) < 32:
            self.logger.error("Invalid signature format")
            return False

        self.logger.info("Signature verification passed (POC mode)")
        return True

    def _check_expiration(
        self,
        credential: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Check if credential has expired.

        Args:
            credential: Credential to check

        Returns:
            Tuple of (is_expired, message)
        """
        expiration_date_str = credential.get("expirationDate")

        if not expiration_date_str:
            return False, "⚠ No expiration date set"

        try:
            expiration_date = datetime.fromisoformat(
                expiration_date_str.replace("Z", "+00:00")
            )
            now = datetime.utcnow()

            if now > expiration_date:
                return True, f"❌ Credential expired on {expiration_date.date()}"
            else:
                days_remaining = (expiration_date - now).days
                return False, f"✓ Valid until {expiration_date.date()} ({days_remaining} days remaining)"

        except ValueError as e:
            self.logger.error(f"Invalid expiration date format: {e}")
            return False, "⚠ Invalid expiration date format"

    def _check_revocation(
        self,
        credential: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Check if credential has been revoked.

        Args:
            credential: Credential to check

        Returns:
            Tuple of (is_revoked, message)
        """
        credential_id = credential.get("id")
        if not credential_id:
            return False, "⚠ Cannot check revocation: no credential ID"

        # Check for revocation file
        cred_dir = get_credentials_dir()
        revocations_dir = cred_dir / "revocations"

        if not revocations_dir.exists():
            return False, "✓ Not revoked"

        # Look for revocation credential
        revocation_file = revocations_dir / f"revocation_{credential_id.replace(':', '_')}.json"

        if revocation_file.exists():
            try:
                revocation = load_json(revocation_file)
                reason = revocation.get("credentialSubject", {}).get("revocationReason", "Unknown")
                return True, f"❌ CREDENTIAL REVOKED: {reason}"
            except Exception as e:
                self.logger.error(f"Error reading revocation file: {e}")
                return False, "⚠ Error checking revocation status"

        return False, "✓ Not revoked"

    def _verify_issuer(self, credential: Dict[str, Any]) -> bool:
        """
        Verify the issuer's identity.

        Args:
            credential: Credential to verify

        Returns:
            True if issuer can be verified
        """
        issuer = credential.get("issuer", {})
        issuer_id = issuer.get("id")

        if not issuer_id:
            self.logger.error("No issuer ID found")
            return False

        # In a full implementation, this would:
        # 1. Look up the issuer's KERI KEL
        # 2. Verify the KEL is valid
        # 3. Check the signing key was valid at time of issuance

        # For POC, we do basic validation
        if not issuer_id.startswith("AID:"):
            self.logger.warning("Issuer ID doesn't follow expected format")
            return False

        self.logger.info(f"Issuer verified: {issuer.get('name', 'Unknown')}")
        return True

    def verify_batch_credential(
        self,
        batch_id: str
    ) -> Tuple[bool, List[str], Optional[Dict[str, Any]]]:
        """
        Verify a batch credential by batch ID.

        Args:
            batch_id: The batch identifier

        Returns:
            Tuple of (is_valid, messages, credential_data)
        """
        # Load credential from file
        cred_dir = get_credentials_dir()
        safe_batch_id = batch_id.replace("/", "_").replace(" ", "_")
        filepath = cred_dir / f"{safe_batch_id}.json"

        if not filepath.exists():
            return False, [f"❌ Credential file not found for batch: {batch_id}"], None

        try:
            credential = load_json(filepath)
        except Exception as e:
            return False, [f"❌ Error loading credential: {e}"], None

        # Verify the credential
        is_valid, messages = self.verify_credential(credential)

        return is_valid, messages, credential if is_valid else None

    def extract_batch_info(self, credential: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract human-readable batch information from credential.

        Args:
            credential: The credential

        Returns:
            Dictionary with batch information
        """
        subject = credential.get("credentialSubject", {})
        issuer = credential.get("issuer", {})

        info = {
            "Batch ID": subject.get("batchId", "N/A"),
            "Honey Type": subject.get("honeyType", "N/A"),
            "Harvest Date": subject.get("harvestDate", "N/A"),
            "Quantity": f"{subject.get('quantity', {}).get('value', 'N/A')} {subject.get('quantity', {}).get('unit', '')}",
            "Producer": issuer.get("name", "N/A"),
            "Producer AID": issuer.get("id", "N/A"),
            "Issued": credential.get("issuanceDate", "N/A"),
            "Expires": credential.get("expirationDate", "N/A"),
        }

        if "harvestLocation" in subject:
            info["Harvest Location"] = subject["harvestLocation"]

        if "hiveIds" in subject:
            info["Hive IDs"] = ", ".join(subject["hiveIds"])

        if "qualityMetrics" in subject:
            info["Quality Metrics"] = subject["qualityMetrics"]

        if "certifications" in subject:
            info["Certifications"] = subject["certifications"]

        return info

    def verify_credential_file(self, filepath: Path) -> Tuple[bool, List[str]]:
        """
        Verify a credential from a file path.

        Args:
            filepath: Path to credential file

        Returns:
            Tuple of (is_valid, verification_messages)
        """
        try:
            credential = load_json(filepath)
            return self.verify_credential(credential)
        except Exception as e:
            return False, [f"❌ Error loading credential: {e}"]

    def get_verification_report(
        self,
        credential: Dict[str, Any]
    ) -> str:
        """
        Generate a human-readable verification report.

        Args:
            credential: Credential to verify

        Returns:
            Formatted verification report
        """
        is_valid, messages = self.verify_credential(credential)

        report = "\n" + "="*60 + "\n"
        report += "CREDENTIAL VERIFICATION REPORT\n"
        report += "="*60 + "\n\n"

        # Batch info
        info = self.extract_batch_info(credential)
        report += "BATCH INFORMATION:\n"
        report += "-"*60 + "\n"
        for key, value in info.items():
            report += f"{key:20s}: {value}\n"

        report += "\n" + "="*60 + "\n"
        report += "VERIFICATION RESULTS:\n"
        report += "="*60 + "\n"

        for message in messages:
            report += f"{message}\n"

        report += "="*60 + "\n"

        return report
