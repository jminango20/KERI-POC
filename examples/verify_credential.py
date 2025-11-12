#!/usr/bin/env python3
"""
Verify a Honey Batch Credential

This script demonstrates verifying a honey batch credential.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from honey_producer import CredentialVerifier
from honey_producer.utils import get_credentials_dir, load_json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import argparse


def main():
    """Verify a batch credential."""
    console = Console()

    parser = argparse.ArgumentParser(
        description="Verify a honey batch credential"
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--batch-id",
        type=str,
        help="Batch ID to verify"
    )
    group.add_argument(
        "--credential-file",
        type=str,
        help="Path to credential file"
    )

    parser.add_argument(
        "--skip-expiration",
        action="store_true",
        help="Skip expiration date check"
    )
    parser.add_argument(
        "--skip-revocation",
        action="store_true",
        help="Skip revocation check"
    )

    args = parser.parse_args()

    console.print("\n[bold cyan]Verifying Honey Batch Credential...[/bold cyan]\n")

    # Create verifier
    verifier = CredentialVerifier()

    # Determine credential source
    if args.batch_id:
        console.print(f"[cyan]Verifying batch:[/cyan] {args.batch_id}\n")
        is_valid, messages, credential = verifier.verify_batch_credential(
            args.batch_id
        )
    else:
        credential_path = Path(args.credential_file)
        console.print(f"[cyan]Verifying credential file:[/cyan] {credential_path}\n")

        if not credential_path.exists():
            console.print(f"[red]✗ Credential file not found: {credential_path}[/red]")
            return 1

        try:
            credential = load_json(credential_path)
            is_valid, messages = verifier.verify_credential(
                credential,
                check_expiration=not args.skip_expiration,
                check_revocation=not args.skip_revocation,
            )
        except Exception as e:
            console.print(f"[red]✗ Error loading credential: {e}[/red]")
            return 1

    # Display verification results
    if is_valid:
        console.print(Panel.fit(
            "[bold green]✓✓✓ CREDENTIAL VERIFICATION PASSED ✓✓✓[/bold green]\n\n"
            "This credential is authentic and valid.",
            title="Verification Result",
            border_style="green"
        ))
    else:
        console.print(Panel.fit(
            "[bold red]✗✗✗ CREDENTIAL VERIFICATION FAILED ✗✗✗[/bold red]\n\n"
            "This credential is NOT valid or has issues.",
            title="Verification Result",
            border_style="red"
        ))

    # Show verification messages
    console.print("\n[bold]Verification Checks:[/bold]")
    for message in messages[1:]:  # Skip the summary message
        console.print(f"  {message}")

    # If valid and credential exists, show batch information
    if credential and (is_valid or args.batch_id):
        batch_info = verifier.extract_batch_info(credential)

        console.print("\n")
        table = Table(title="Batch Information", show_header=True)
        table.add_column("Property", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")

        for key, value in batch_info.items():
            if isinstance(value, dict):
                # Handle nested dictionaries
                for sub_key, sub_value in value.items():
                    table.add_row(f"{key} - {sub_key}", str(sub_value))
            elif isinstance(value, list):
                # Handle lists
                for item in value:
                    if isinstance(item, dict):
                        for sub_key, sub_value in item.items():
                            table.add_row(f"{key} - {sub_key}", str(sub_value))
                    else:
                        table.add_row(key, str(item))
            else:
                table.add_row(key, str(value))

        console.print(table)

    # Return exit code
    return 0 if is_valid else 1


if __name__ == "__main__":
    sys.exit(main())
