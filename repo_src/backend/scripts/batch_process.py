#!/usr/bin/env python3
"""
Batch Processing Script for LifeOS

This script processes all text files in a directory and ingests them into the social graph.
Useful for bulk importing transcripts, notes, or other text files.

Usage:
    python scripts/batch_process.py /path/to/files
    python scripts/batch_process.py /path/to/files --source-type transcript
    python scripts/batch_process.py /path/to/files --enrich
"""

import sys
import os
import asyncio
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from dotenv import load_dotenv
load_dotenv()

from repo_src.backend.database.connection import SessionLocal
from repo_src.backend.pipelines.ingestion_pipeline import get_ingestion_pipeline
from repo_src.backend.pipelines.profile_enrichment import ProfileEnrichmentPipeline


def find_text_files(directory: str) -> List[Path]:
    """Find all text files in a directory recursively."""
    directory_path = Path(directory)

    if not directory_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not directory_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    # Supported text file extensions
    text_extensions = {'.txt', '.md', '.markdown', '.text', '.log'}

    text_files = []
    for ext in text_extensions:
        text_files.extend(directory_path.rglob(f'*{ext}'))

    return sorted(text_files)


async def process_file(
    file_path: Path,
    db: Any,
    pipeline: Any,
    source_type: str = "batch_file"
) -> Dict[str, Any]:
    """Process a single file."""
    try:
        print(f"Processing: {file_path.name}")

        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()

        if not text.strip():
            print(f"  ⚠️  Skipping empty file: {file_path.name}")
            return {"success": False, "error": "Empty file"}

        # Extract file metadata
        stats = file_path.stat()
        file_date = datetime.fromtimestamp(stats.st_mtime)

        # Ingest text
        result = await pipeline.ingest_text(
            text=text,
            db=db,
            source_type=source_type,
            source_id=str(file_path.name),
            interaction_date=file_date,
            use_claude_extraction=False,
            auto_enrich=False  # We'll enrich separately if requested
        )

        print(f"  ✓ Found {result['entities_found']} entities")
        print(f"    Created: {result['people_created']}, Updated: {result['people_updated']}")

        return {"success": True, "result": result}

    except UnicodeDecodeError:
        print(f"  ✗ Error: {file_path.name} is not a valid text file")
        return {"success": False, "error": "Not a text file"}
    except Exception as e:
        print(f"  ✗ Error processing {file_path.name}: {e}")
        return {"success": False, "error": str(e)}


async def batch_process_directory(
    directory: str,
    source_type: str = "batch_file",
    enrich_profiles: bool = False
):
    """Process all text files in a directory."""
    print("=" * 70)
    print("LifeOS Batch Processing")
    print("=" * 70)
    print(f"\nDirectory: {directory}")
    print(f"Source Type: {source_type}")
    print(f"Enrich Profiles: {enrich_profiles}")
    print()

    # Find files
    print("Searching for text files...")
    files = find_text_files(directory)

    if not files:
        print("No text files found.")
        return

    print(f"Found {len(files)} text files")
    print()

    # Initialize database and pipeline
    db = SessionLocal()
    pipeline = get_ingestion_pipeline()

    # Process files
    results = {
        "total_files": len(files),
        "successful": 0,
        "failed": 0,
        "total_entities": 0,
        "total_people_created": 0,
        "total_people_updated": 0,
        "total_interactions": 0
    }

    try:
        for file_path in files:
            result = await process_file(file_path, db, pipeline, source_type)

            if result["success"]:
                results["successful"] += 1
                data = result["result"]
                results["total_entities"] += data.get("entities_found", 0)
                results["total_people_created"] += data.get("people_created", 0)
                results["total_people_updated"] += data.get("people_updated", 0)
                results["total_interactions"] += data.get("interactions_created", 0)
            else:
                results["failed"] += 1

            print()  # Blank line between files

        # Enrich profiles if requested
        if enrich_profiles:
            print("=" * 70)
            print("Enriching Profiles")
            print("=" * 70)
            print()

            enrichment_pipeline = ProfileEnrichmentPipeline()
            enrich_result = enrichment_pipeline.enrich_all_profiles(db, min_interactions=1)

            print(f"✓ Enriched {enrich_result['enriched']} profiles")
            print(f"  Skipped: {enrich_result['skipped']} (insufficient interactions)")
            print(f"  Failed: {enrich_result['failed']}")
            print()

    finally:
        db.close()

    # Print summary
    print("=" * 70)
    print("Batch Processing Complete")
    print("=" * 70)
    print(f"\nFiles Processed: {results['total_files']}")
    print(f"  Successful: {results['successful']}")
    print(f"  Failed: {results['failed']}")
    print()
    print(f"Entities Found: {results['total_entities']}")
    print(f"People Created: {results['total_people_created']}")
    print(f"People Updated: {results['total_people_updated']}")
    print(f"Interactions Recorded: {results['total_interactions']}")
    print()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Batch process text files into LifeOS social graph"
    )
    parser.add_argument(
        "directory",
        help="Directory containing text files to process"
    )
    parser.add_argument(
        "--source-type",
        default="batch_file",
        help="Source type for all files (default: batch_file)"
    )
    parser.add_argument(
        "--enrich",
        action="store_true",
        help="Enrich all profiles after ingestion (requires OpenRouter API key)"
    )

    args = parser.parse_args()

    # Run batch processing
    asyncio.run(batch_process_directory(
        directory=args.directory,
        source_type=args.source_type,
        enrich_profiles=args.enrich
    ))


if __name__ == "__main__":
    main()
