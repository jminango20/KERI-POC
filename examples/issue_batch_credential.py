#!/usr/bin/env python3
"""
Issue a Honey Batch Credential

This script demonstrates issuing a verifiable credential for a honey batch.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from honey_producer import ProducerIdentity, CredentialIssuer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.json import JSON
import argparse
import json


def main():
    """Issue a batch credential."""
    console = Console()

    parser = argparse.ArgumentParser(
        description="Issue a verifiable credential for a honey batch"
    )
    parser.add_argument(
        "--producer-file",
        type=str,
        required=True,
        help="Path to producer identity file"
    )
    parser.add_argument(
        "--batch-id",
        type=str,
        required=True,
        help="Unique batch identifier"
    )
    parser.add_argument(
        "--honey-type",
        type=str,
        required=True,
        help="Type of honey (e.g., Wildflower, Clover, Manuka)"
    )
    parser.add_argument(
        "--harvest-date",
        type=str,
        required=True,
        help="Harvest date in ISO format (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Quantity of honey"
    )
    parser.add_argument(
        "--unit",
        type=str,
        default="kg",
        help="Unit of measurement (default: kg)"
    )
    parser.add_argument(
        "--location",
        type=str,
        help="Harvest location"
    )
    parser.add_argument(
        "--hive-ids",
        type=str,
        help="Comma-separated list of hive IDs"
    )
    parser.add_argument(
        "--moisture",
        type=float,
        help="Moisture content percentage"
    )
    parser.add_argument(
        "--organic",
        action="store_true",
        help="Mark as organic certified"
    )
    parser.add_argument(
        "--validity-days",
        type=int,
        default=365,
        help="Credential validity in days (default: 365)"
    )

    args = parser.parse_args()

    console.print("\n[bold cyan]Issuing Honey Batch Credential...[/bold cyan]\n")

    # Load producer identity
    try:
        producer = ProducerIdentity.import_identity(Path(args.producer_file))
        console.print(f"[green]✓[/green] Loaded producer identity: {producer.name}")
    except Exception as e:
        console.print(f"[red]✗ Error loading producer identity: {e}[/red]")
        return 1

    # Prepare optional data
    hive_ids = None
    if args.hive_ids:
        hive_ids = [h.strip() for h in args.hive_ids.split(",")]

    quality_metrics = {}
    if args.moisture is not None:
        quality_metrics["moisture_content"] = {
            "value": args.moisture,
            "unit": "%"
        }

    certifications = []
    if args.organic:
        certifications.append({
            "type": "Organic Certification",
            "certified": True,
            "certification_date": datetime.now().date().isoformat()
        })

    # Create issuer
    issuer = CredentialIssuer(producer)

    # Issue the credential
    try:
        credential = issuer.issue_batch_credential(
            batch_id=args.batch_id,
            honey_type=args.honey_type,
            harvest_date=args.harvest_date,
            quantity=args.quantity,
            quantity_unit=args.unit,
            location=args.location,
            hive_ids=hive_ids,
            quality_metrics=quality_metrics if quality_metrics else None,
            certifications=certifications if certifications else None,
            validity_days=args.validity_days,
        )

        console.print(Panel.fit(
            f"[bold green]✓ Credential Issued Successfully![/bold green]\n\n"
            f"Batch ID: [cyan]{args.batch_id}[/cyan]\n"
            f"Credential ID: [yellow]{credential['id']}[/yellow]",
            title="Success",
            border_style="green"
        ))

        # Show credential details in a table
        table = Table(title="Credential Details", show_header=True)
        table.add_column("Property", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")

        table.add_row("Batch ID", args.batch_id)
        table.add_row("Honey Type", args.honey_type)
        table.add_row("Harvest Date", args.harvest_date)
        table.add_row("Quantity", f"{args.quantity} {args.unit}")
        if args.location:
            table.add_row("Location", args.location)
        if hive_ids:
            table.add_row("Hive IDs", ", ".join(hive_ids))
        if args.moisture:
            table.add_row("Moisture Content", f"{args.moisture}%")
        if args.organic:
            table.add_row("Organic Certified", "Yes")

        table.add_row("Issuer", producer.name)
        table.add_row("Issuer AID", producer.aid)
        table.add_row("Issued", credential["issuanceDate"])
        table.add_row("Expires", credential["expirationDate"])
        table.add_row("Credential ID", credential["id"])

        console.print("\n")
        console.print(table)

        # Show QR code data
        qr_data = issuer.create_batch_qr_data(credential)

        console.print("\n[bold]QR Code Data (for product labels):[/bold]")
        console.print(JSON(json.dumps(qr_data, indent=2)))

        console.print("\n[bold green]Next Steps:[/bold green]")
        console.print(f"1. Credential saved to: [cyan]credentials/{args.batch_id}.json[/cyan]")
        console.print("2. Verify the credential using:")
        console.print(f"   [cyan]python examples/verify_credential.py --batch-id {args.batch_id}[/cyan]")
        console.print("3. Generate QR codes for product labels using the QR data above\n")

    except Exception as e:
        console.print(f"[red]✗ Error issuing credential: {e}[/red]")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
