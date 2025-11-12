#!/usr/bin/env python3
"""
Create a Honey Producer Identity

This script demonstrates creating a KERI-based identity for a honey producer.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from honey_producer import ProducerIdentity
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import argparse


def main():
    """Create a producer identity."""
    console = Console()

    parser = argparse.ArgumentParser(
        description="Create a KERI identity for a honey producer"
    )
    parser.add_argument(
        "--name",
        type=str,
        required=True,
        help="Producer's business name"
    )
    parser.add_argument(
        "--location",
        type=str,
        help="Geographic location of the producer"
    )
    parser.add_argument(
        "--contact",
        type=str,
        help="Contact email or phone"
    )
    parser.add_argument(
        "--website",
        type=str,
        help="Producer's website"
    )

    args = parser.parse_args()

    # Create metadata
    metadata = {}
    if args.location:
        metadata["location"] = args.location
    if args.contact:
        metadata["contact"] = args.contact
    if args.website:
        metadata["website"] = args.website

    console.print("\n[bold cyan]Creating Honey Producer Identity...[/bold cyan]\n")

    # Create the producer identity
    producer = ProducerIdentity(name=args.name, metadata=metadata)

    # Generate the identity (AID)
    aid = producer.create_identity()

    # Export the identity
    filepath = producer.export_identity()

    # Display results
    console.print(Panel.fit(
        f"[bold green]✓ Identity Created Successfully![/bold green]\n\n"
        f"Producer: [cyan]{args.name}[/cyan]\n"
        f"AID: [yellow]{aid}[/yellow]",
        title="Success",
        border_style="green"
    ))

    # Show details in a table
    table = Table(title="Identity Details", show_header=True)
    table.add_column("Property", style="cyan", no_wrap=True)
    table.add_column("Value", style="white")

    table.add_row("Business Name", args.name)
    table.add_row("Autonomous Identifier (AID)", aid)
    table.add_row("Public Key", producer.current_keys["public"][:40] + "...")

    if metadata:
        for key, value in metadata.items():
            table.add_row(key.capitalize(), str(value))

    table.add_row("Identity File", str(filepath))
    table.add_row("KEL Length", str(len(producer.kel)))

    console.print("\n")
    console.print(table)

    console.print("\n[bold green]Next Steps:[/bold green]")
    console.print("1. Keep your identity file secure - it contains your private keys")
    console.print("2. Use this identity to issue credentials for your honey batches")
    console.print(f"3. Run: [cyan]python examples/issue_batch_credential.py --producer-file {filepath}[/cyan]\n")


if __name__ == "__main__":
    main()
