from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
from config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class MongoDB:
    """MongoDB connection manager."""
    
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None
    
    @classmethod
    async def connect_to_database(cls):
        """Establish connection to MongoDB."""
        try:
            logger.info("Connecting to MongoDB...")
            cls.client = AsyncIOMotorClient(settings.mongodb_uri)
            cls.db = cls.client[settings.db_name]
            
            # Verify connection
            await cls.client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB database: {settings.db_name}")
            
            # Create indexes
            await cls.create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    @classmethod
    async def close_database_connection(cls):
        """Close MongoDB connection."""
        if cls.client:
            logger.info("Closing MongoDB connection...")
            cls.client.close()
            logger.info("MongoDB connection closed")
    
    @classmethod
    async def create_indexes(cls):
        """Create necessary indexes on the collection."""
        try:
            collection = cls.db[settings.collection_name]
            
            # Create text index for BM25-style search
            await collection.create_index([
                ("title", "text"),
                ("description", "text"),
                ("acceptance_criteria", "text")
            ], name="text_search_index")
            
            # Create index on id field
            await collection.create_index([("id", ASCENDING)], unique=True, name="id_index")
            
            # Create index on epic and priority for filtering
            await collection.create_index([("epic", ASCENDING)], name="epic_index")
            await collection.create_index([("priority", ASCENDING)], name="priority_index")
            
            logger.info("Indexes created successfully")
            
        except Exception as e:
            logger.warning(f"Error creating indexes: {e}")
    
    @classmethod
    def get_collection(cls):
        """Get the stories collection."""
        return cls.db[settings.collection_name]


# Global database instance
db = MongoDB()
