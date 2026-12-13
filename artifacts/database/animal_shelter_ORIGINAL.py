"""
animal_shelter.py

Reusable CRUD module for the CS 340 Grazioso Salvare Project One assignment.
This module connects to MongoDB and provides Create, Read, Update, and Delete
operations for the Austin Animal Center animal shelter database.
"""

from typing import Any, Dict, List, Optional

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter:
    """CRUD operations for the Austin Animal Center MongoDB collection."""

    def __init__(
        self,
        username: str,
        password: str,
        host: str = "localhost",
        port: int = 27017,
        database: str = "aac",
        collection: str = "animals",
        auth_source: str = "aac",
    ) -> None:
        """
        Initialize a connection to the MongoDB database and collection.

        Args:
            username: MongoDB username, such as 'aacuser'.
            password: MongoDB password for the user.
            host: MongoDB host name or IP address.
            port: MongoDB port number.
            database: Name of the MongoDB database.
            collection: Name of the collection in the database.
            auth_source: Database used to authenticate the user.
        """
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.database_name = database
        self.collection_name = collection
        self.auth_source = auth_source

        connection_string = (
            f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}/"
            f"?authSource={self.auth_source}"
        )

        self.client = MongoClient(connection_string)
        self.database = self.client[self.database_name]
        self.collection = self.database[self.collection_name]

    def create(self, data: Dict[str, Any]) -> bool:
        """
        Insert one document into the collection.

        Args:
            data: Dictionary containing the key/value pairs for the document.

        Returns:
            True when the insert succeeds; False otherwise.
        """
        if not data or not isinstance(data, dict):
            return False

        try:
            result = self.collection.insert_one(data)
            return result.acknowledged
        except PyMongoError:
            return False

    def read(self, query: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Find documents in the collection using MongoDB find().

        Args:
            query: Dictionary containing the lookup pair(s) for the search.
                   If no query is provided, all documents are returned.

        Returns:
            A list of matching documents, or an empty list if the query fails.
        """
        if query is None:
            query = {}

        if not isinstance(query, dict):
            return []

        try:
            return list(self.collection.find(query))
        except PyMongoError:
            return []

    def update(
        self,
        query: Dict[str, Any],
        update_values: Dict[str, Any],
        many: bool = False,
    ) -> int:
        """
        Update matching document(s) in the collection.

        Args:
            query: Dictionary containing the lookup pair(s) for the search.
            update_values: Dictionary containing fields and values to update.
                           This method wraps the values in MongoDB's $set operator.
            many: When True, update all matching documents. When False, update one.

        Returns:
            The number of documents modified.
        """
        if not query or not isinstance(query, dict):
            return 0

        if not update_values or not isinstance(update_values, dict):
            return 0

        try:
            update_command = {"$set": update_values}
            if many:
                result = self.collection.update_many(query, update_command)
            else:
                result = self.collection.update_one(query, update_command)
            return result.modified_count
        except PyMongoError:
            return 0

    def delete(self, query: Dict[str, Any], many: bool = False) -> int:
        """
        Delete matching document(s) from the collection.

        Args:
            query: Dictionary containing the lookup pair(s) for the search.
            many: When True, delete all matching documents. When False, delete one.

        Returns:
            The number of documents deleted.
        """
        if not query or not isinstance(query, dict):
            return 0

        try:
            if many:
                result = self.collection.delete_many(query)
            else:
                result = self.collection.delete_one(query)
            return result.deleted_count
        except PyMongoError:
            return 0
