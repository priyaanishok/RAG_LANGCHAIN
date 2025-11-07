#!/usr/bin/env python
"""
Script to ingest user stories from JSON file into MongoDB.
This script should be run from the backend directory.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from database import db
from ingestion import ingestion_service
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main ingestion function."""
    try:
        # Connect to database
        logger.info("Connecting to MongoDB...")
        await db.connect_to_database()
        
        # Ingest stories
        file_path = "../data/user_stories.json"
        logger.info(f"Starting ingestion from {file_path}")
        logger.info("This may take 5-10 minutes for 100 stories...")
        
        count = await ingestion_service.ingest_stories_from_file(file_path)
        
        logger.info(f"✅ Successfully ingested {count} stories!")
        
    except Exception as e:
        logger.error(f"❌ Error during ingestion: {e}")
        sys.exit(1)
    finally:
        await db.close_database_connection()


if __name__ == "__main__":
    asyncio.run(main())
