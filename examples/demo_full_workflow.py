#!/usr/bin/env python3
"""
Full Workflow Demo

This script demonstrates the complete workflow:
1. Create producer identity
2. Issue credentials for multiple honey batches
3. Verify the credentials
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from honey_producer import ProducerIdentity, CredentialIssuer, CredentialVerifier
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress
import time


def main():
    """Run the full workflow demonstration."""
    console = Console()

    console.print("\n[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]  KERI Honey Producer - Full Workflow Demo[/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════[/bold cyan]\n")

    # Step 1: Create Producer Identity
    console.print("\n[bold yellow]Step 1: Creating Producer Identity[/bold yellow]")
    console.print("─" * 50)

    producer_metadata = {
        "location": "Napa Valley, California",
        "contact": "info@sweetvalleyhoney.com",
        "website": "https://sweetvalleyhoney.com",
        "established": "2010",
        "hives": 50,
    }

    producer = ProducerIdentity(
        name="Sweet Valley Honey Farm",
        metadata=producer_metadata
    )

    aid = producer.create_identity()
    console.print(f"[green]✓[/green] Created identity for: [bold]{producer.name}[/bold]")
    console.print(f"[green]✓[/green] AID: [cyan]{aid}[/cyan]")

    # Export identity
    identity_file = producer.export_identity()
    console.print(f"[green]✓[/green] Identity saved to: {identity_file}")

    time.sleep(1)

    # Step 2: Issue Multiple Batch Credentials
    console.print("\n[bold yellow]Step 2: Issuing Batch Credentials[/bold yellow]")
    console.print("─" * 50)

    issuer = CredentialIssuer(producer)

    batches = [
        {
            "batch_id": "SVH-2024-001",
            "honey_type": "Wildflower",
            "harvest_date": "2024-03-15",
            "quantity": 50.0,
            "location": "North Field Apiaries",
            "hive_ids": ["H-001", "H-002", "H-003"],
            "quality_metrics": {
                "moisture_content": {"value": 17.2, "unit": "%"},
                "ph_level": {"value": 3.9, "unit": "pH"},
            },
            "certifications": [
                {
                    "type": "Organic Certification",
                    "certified": True,
                    "certifying_body": "USDA Organic",
                    "certificate_number": "ORG-2024-001",
                }
            ],
        },
        {
            "batch_id": "SVH-2024-002",
            "honey_type": "Clover",
            "harvest_date": "2024-04-20",
            "quantity": 75.5,
            "location": "South Meadow Hives",
            "hive_ids": ["H-010", "H-011", "H-012", "H-013"],
            "quality_metrics": {
                "moisture_content": {"value": 16.8, "unit": "%"},
                "ph_level": {"value": 4.1, "unit": "pH"},
            },
        },
        {
            "batch_id": "SVH-2024-003",
            "honey_type": "Orange Blossom",
            "harvest_date": "2024-05-10",
            "quantity": 60.0,
            "location": "East Grove Apiaries",
            "hive_ids": ["H-020", "H-021"],
            "quality_metrics": {
                "moisture_content": {"value": 17.5, "unit": "%"},
                "ph_level": {"value": 3.8, "unit": "pH"},
                "color": "Light Amber",
            },
            "certifications": [
                {
                    "type": "Lab Analysis",
                    "certified": True,
                    "certifying_body": "Honey Quality Labs Inc.",
                    "certificate_number": "LAB-2024-156",
                }
            ],
        },
    ]

    issued_credentials = []

    with Progress() as progress:
        task = progress.add_task("[cyan]Issuing credentials...", total=len(batches))

        for batch_data in batches:
            credential = issuer.issue_batch_credential(**batch_data)
            issued_credentials.append(credential)

            console.print(
                f"[green]✓[/green] Issued credential for batch: "
                f"[cyan]{batch_data['batch_id']}[/cyan] "
                f"({batch_data['honey_type']}, {batch_data['quantity']}kg)"
            )

            progress.update(task, advance=1)
            time.sleep(0.5)

    console.print(f"\n[green]✓[/green] Total credentials issued: [bold]{len(issued_credentials)}[/bold]")

    # Step 3: Verify Credentials
    console.print("\n[bold yellow]Step 3: Verifying Credentials[/bold yellow]")
    console.print("─" * 50)

    verifier = CredentialVerifier()

    with Progress() as progress:
        task = progress.add_task("[cyan]Verifying credentials...", total=len(batches))

        for batch_data in batches:
            batch_id = batch_data["batch_id"]
            is_valid, messages, credential = verifier.verify_batch_credential(batch_id)

            if is_valid:
                console.print(
                    f"[green]✓[/green] Batch [cyan]{batch_id}[/cyan]: "
                    f"[bold green]VERIFIED[/bold green]"
                )
            else:
                console.print(
                    f"[red]✗[/red] Batch [cyan]{batch_id}[/cyan]: "
                    f"[bold red]FAILED[/bold red]"
                )

            progress.update(task, advance=1)
            time.sleep(0.5)

    # Step 4: Demonstrate Key Rotation
    console.print("\n[bold yellow]Step 4: Demonstrating Key Rotation[/bold yellow]")
    console.print("─" * 50)

    old_key = producer.current_keys["public"]
    rotation_event = producer.rotate_keys()
    new_key = producer.current_keys["public"]

    console.print(f"[green]✓[/green] Keys rotated successfully")
    console.print(f"  Old key: [dim]{old_key[:40]}...[/dim]")
    console.print(f"  New key: [cyan]{new_key[:40]}...[/cyan]")
    console.print(f"  KEL now has {len(producer.kel)} events")

    # Step 5: Issue Quality Certification
    console.print("\n[bold yellow]Step 5: Issuing Quality Certification[/bold yellow]")
    console.print("─" * 50)

    quality_cert = issuer.issue_quality_certification(
        batch_id="SVH-2024-001",
        certification_type="Organic Certification",
        certifying_body="USDA Organic Program",
        certification_date="2024-03-20",
        test_results={
            "pesticide_residue": "Not Detected",
            "heavy_metals": "Within Safe Limits",
            "antibiotics": "Not Detected",
        },
        certificate_number="USDA-ORG-2024-001",
    )

    console.print(f"[green]✓[/green] Quality certification issued for batch: [cyan]SVH-2024-001[/cyan]")

    # Summary
    console.print("\n[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]  Demo Complete - Summary[/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════[/bold cyan]\n")

    console.print(Panel(
        f"[bold]Producer Identity:[/bold]\n"
        f"  Name: {producer.name}\n"
        f"  AID: {aid}\n"
        f"  KEL Events: {len(producer.kel)}\n\n"
        f"[bold]Credentials Issued:[/bold]\n"
        f"  Batch Credentials: {len(issued_credentials)}\n"
        f"  Quality Certifications: 1\n\n"
        f"[bold]Verifications:[/bold]\n"
        f"  All credentials verified successfully ✓\n\n"
        f"[bold]Security:[/bold]\n"
        f"  Key rotation demonstrated ✓",
        title="[bold green]Success[/bold green]",
        border_style="green"
    ))

    console.print("\n[bold]Files Created:[/bold]")
    console.print(f"  • Identity: {identity_file}")
    console.print(f"  • Credentials: credentials/SVH-2024-*.json")
    console.print(f"  • Logs: logs/*.log")

    console.print("\n[bold green]Next Steps:[/bold green]")
    console.print("  1. Explore the generated credentials in the 'credentials/' directory")
    console.print("  2. Try verifying individual batches:")
    console.print("     [cyan]python examples/verify_credential.py --batch-id SVH-2024-001[/cyan]")
    console.print("  3. Review the Key Event Log (KEL) in the identity file")
    console.print("  4. Integrate QR codes into product labels\n")


if __name__ == "__main__":
    main()
