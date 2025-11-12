"""
Producer Identity Management using KERI

This module handles the creation and management of a honey producer's
Autonomous Identifier (AID) using KERI.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import secrets

from .utils import (
    get_identities_dir,
    save_json,
    load_json,
    format_timestamp,
    Logger,
    calculate_content_hash
)


class ProducerIdentity:
    """
    Manages a honey producer's KERI-based identity.

    This is a simplified implementation for POC purposes.
    In production, this would use the full keripy library.
    """

    def __init__(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Initialize a producer identity.

        Args:
            name: Producer's business name
            metadata: Additional metadata about the producer
        """
        self.name = name
        self.metadata = metadata or {}
        self.logger = Logger("producer_identity")
        self.aid = None
        self.kel = []  # Key Event Log
        self.current_keys = {}
        self.next_keys = {}

    def create_identity(self) -> str:
        """
        Create a new KERI identity for the producer.

        Returns:
            The Autonomous Identifier (AID)
        """
        self.logger.info(f"Creating identity for producer: {self.name}")

        # Generate inception keys (simplified for POC)
        # In production, this would use keripy's proper key generation
        self.current_keys = self._generate_key_pair()
        self.next_keys = self._generate_key_pair()

        # Create the inception event
        inception_event = self._create_inception_event()

        # Generate the AID (self-certifying identifier)
        # In real KERI, this is derived from the inception event
        self.aid = self._generate_aid(inception_event)

        # Add inception event to KEL
        self.kel.append(inception_event)

        self.logger.info(f"Identity created with AID: {self.aid}")

        return self.aid

    def _generate_key_pair(self) -> Dict[str, str]:
        """
        Generate a cryptographic key pair.

        Returns:
            Dictionary with public and private keys
        """
        # Simplified key generation for POC
        # In production, use proper Ed25519 keys with pysodium
        private_key = secrets.token_hex(32)
        public_key = self._derive_public_key(private_key)

        return {
            "public": public_key,
            "private": private_key,
            "algorithm": "Ed25519",
        }

    def _derive_public_key(self, private_key: str) -> str:
        """
        Derive public key from private key.

        Args:
            private_key: Private key hex string

        Returns:
            Public key hex string
        """
        # Simplified derivation for POC
        # In production, use proper cryptographic key derivation
        return f"pub_{calculate_content_hash({'private': private_key})[:32]}"

    def _create_inception_event(self) -> Dict[str, Any]:
        """
        Create the inception event for the identity.

        Returns:
            Inception event dictionary
        """
        return {
            "version": "1.0",
            "event_type": "inception",
            "sequence_number": 0,
            "timestamp": format_timestamp(),
            "identifier": None,  # Will be set to AID
            "signing_keys": [self.current_keys["public"]],
            "next_keys": [self.next_keys["public"]],
            "witness_threshold": 0,  # No witnesses for this simple POC
            "witnesses": [],
            "configuration": {
                "establishment_only": False,
                "do_not_delegate": True,
            },
            "data": {
                "producer_name": self.name,
                "producer_metadata": self.metadata,
                "inception_date": format_timestamp(),
            },
        }

    def _generate_aid(self, inception_event: Dict[str, Any]) -> str:
        """
        Generate the Autonomous Identifier from inception event.

        Args:
            inception_event: The inception event

        Returns:
            The AID string
        """
        # In real KERI, AID is derived from the inception event content
        # For POC, we'll create a simplified version
        event_hash = calculate_content_hash(inception_event)
        aid = f"AID:{event_hash[:24].upper()}"

        # Update the inception event with the AID
        inception_event["identifier"] = aid

        return aid

    def rotate_keys(self) -> Dict[str, Any]:
        """
        Rotate the signing keys for enhanced security.

        Returns:
            The rotation event
        """
        if not self.aid:
            raise ValueError("Identity must be created before rotating keys")

        self.logger.info(f"Rotating keys for AID: {self.aid}")

        # Current next_keys become the current_keys
        self.current_keys = self.next_keys

        # Generate new next_keys
        self.next_keys = self._generate_key_pair()

        # Create rotation event
        rotation_event = {
            "version": "1.0",
            "event_type": "rotation",
            "sequence_number": len(self.kel),
            "timestamp": format_timestamp(),
            "identifier": self.aid,
            "previous_event_hash": calculate_content_hash(self.kel[-1]),
            "signing_keys": [self.current_keys["public"]],
            "next_keys": [self.next_keys["public"]],
            "witness_threshold": 0,
            "witness_additions": [],
            "witness_removals": [],
        }

        # Add to KEL
        self.kel.append(rotation_event)

        self.logger.info("Key rotation completed")

        return rotation_event

    def sign_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sign data with the current signing key.

        Args:
            data: Data to sign

        Returns:
            Signature information
        """
        if not self.aid:
            raise ValueError("Identity must be created before signing")

        # Create signature (simplified for POC)
        data_hash = calculate_content_hash(data)
        signature = self._create_signature(data_hash, self.current_keys["private"])

        return {
            "signature": signature,
            "signing_key": self.current_keys["public"],
            "signer_aid": self.aid,
            "timestamp": format_timestamp(),
            "algorithm": "Ed25519",
        }

    def _create_signature(self, data_hash: str, private_key: str) -> str:
        """
        Create a digital signature.

        Args:
            data_hash: Hash of data to sign
            private_key: Private key for signing

        Returns:
            Signature string
        """
        # Simplified signature for POC
        # In production, use proper Ed25519 signing
        combined = f"{data_hash}:{private_key}"
        return calculate_content_hash({"signed": combined})

    def verify_signature(
        self,
        data: Dict[str, Any],
        signature_info: Dict[str, Any]
    ) -> bool:
        """
        Verify a signature against data.

        Args:
            data: Original data
            signature_info: Signature information

        Returns:
            True if signature is valid
        """
        # Simplified verification for POC
        data_hash = calculate_content_hash(data)
        expected_signature = self._create_signature(
            data_hash,
            self.current_keys["private"]
        )

        return signature_info["signature"] == expected_signature

    def export_identity(self, filepath: Optional[Path] = None) -> Path:
        """
        Export identity to a JSON file.

        Args:
            filepath: Optional custom filepath

        Returns:
            Path to the exported file
        """
        if not self.aid:
            raise ValueError("Identity must be created before exporting")

        if filepath is None:
            identities_dir = get_identities_dir()
            safe_name = self.name.replace(" ", "_").lower()
            filepath = identities_dir / f"{safe_name}_{self.aid[:8]}.json"

        identity_data = {
            "aid": self.aid,
            "name": self.name,
            "metadata": self.metadata,
            "current_keys": {
                "public": self.current_keys["public"],
                "algorithm": self.current_keys["algorithm"],
            },
            "next_keys": {
                "public": self.next_keys["public"],
                "algorithm": self.next_keys["algorithm"],
            },
            "kel": self.kel,
            "exported_at": format_timestamp(),
        }

        save_json(identity_data, filepath)
        self.logger.info(f"Identity exported to: {filepath}")

        return filepath

    @classmethod
    def import_identity(cls, filepath: Path) -> "ProducerIdentity":
        """
        Import identity from a JSON file.

        Args:
            filepath: Path to the identity file

        Returns:
            ProducerIdentity instance
        """
        identity_data = load_json(filepath)

        producer = cls(
            name=identity_data["name"],
            metadata=identity_data.get("metadata", {})
        )

        producer.aid = identity_data["aid"]
        producer.current_keys = {
            **identity_data["current_keys"],
            "private": "IMPORTED_KEY",  # Private key must be securely stored
        }
        producer.next_keys = {
            **identity_data["next_keys"],
            "private": "IMPORTED_KEY",
        }
        producer.kel = identity_data["kel"]

        producer.logger.info(f"Identity imported from: {filepath}")

        return producer

    def get_public_info(self) -> Dict[str, Any]:
        """
        Get public information about the identity.

        Returns:
            Dictionary with public information
        """
        return {
            "aid": self.aid,
            "name": self.name,
            "metadata": self.metadata,
            "current_public_key": self.current_keys["public"],
            "kel_length": len(self.kel),
            "created_at": self.kel[0]["timestamp"] if self.kel else None,
        }

    def __repr__(self) -> str:
        return f"ProducerIdentity(name='{self.name}', aid='{self.aid}')"
