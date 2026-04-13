"""
    The Python script establishes an asynchronous connection to a MongoDB database, performs CRUD operations
    on mongo documents.
 """

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv

import asyncio
import logging
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s:%(message)s")
log = logging.getLogger(__name__)

load_dotenv()

BOOK = {
    "isbn": "301",
    "name": "Python and MongoDB",
    "meta": {"version": "MongoDB 7.0"},
    "price": 40,
}
MANY_BOOKS = [
    {
        "isbn": "302",
        "name": "Python and MongoDB",
        "meta": {"version": "MongoDB 7.0"},
        "price": 60,
    },
    {
        "isbn": "303",
        "name": "Advanced MongoDB Techniques",
        "meta": {"version": "MongoDB"},
        "price": 70,
    },
]

FIND_ONE_QUERY = {"isbn": "301"}
FIND_MANY_QUERY = {"price": {"$gt": 50}}
UDPATE_FILTER = {"name": "Advanced MongoDB Techniques"}
UPDATE_SETTER = {"$set": {"price": 75}}
DELETE_ONE_FILTER = {"isbn": "301"}


async def get_db_uri():
    """
    The function `get_db_uri` retrieves environment variables and constructs a MongoDB URI for database
    connection.

    Returns:
      The function `get_db_uri()` returns a MongoDB connection URI string
    """

    db_user = os.getenv("db_user")
    db_password = os.getenv("db_password")
    db_name = os.getenv("db_name")
    db_app_name = os.getenv("db_app_name")
    db_uri = f"mongodb+srv://{db_user}:{db_password}@{db_name}/?retryWrites=true&w=majority&appName={db_app_name}"
    return db_uri


async def get_mongo_client():
    """
    The function `get_mongo_client` establishes a connection to a MongoDB database using an asynchronous
    approach in Python.

    Returns:
      The `get_mongo_client` function returns a MongoDB client object if the connection to the MongoDB
    deployment is successful. If there is an exception during the connection attempt, it returns `None`.
    """
    uri = await get_db_uri()
    client = AsyncIOMotorClient(uri, server_api=ServerApi("1"))
    try:
        await client.admin.command("ping")
        log.info("Pinged your deployment. You successfully connected to MongoDB!")
        return client
    except Exception as e:
        log.info(e)
        return None


async def drop_collection(mng_collection):
    """
    The function `drop_collection` drops a specified collection from a MongoDB database using
    asynchronous programming in Python.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
    Returns:
      The function `drop_collection` is returning the result of dropping the collection specified by
    `collection_name`. This result could indicate whether the operation was successful or any relevant
    information about the drop operation.
    """
    drop_result = await mng_collection.drop()
    return drop_result


async def insert_book(mng_collection, book):
    """
    The function `insert_book` inserts a book document into a MongoDB collection and returns the result
    of the insertion.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
      book: The `book` parameter is the data representing a book that you want to insert into a MongoDB
    collection. It typically includes information such as the book title, author, publication date,
    genre, etc.

    Returns:
      The function `insert_book` is returning the result of the `insert_one` operation on the MongoDB
    collection. This result typically includes information about the success of the insertion operation,
    such as the inserted document's `_id` and other metadata.
    """
    insert_result = await mng_collection.insert_one(book)
    return insert_result


async def insert_books(mng_collection, books):
    """
    The function `insert_books` inserts multiple books into a MongoDB collection and returns the result
    of the insertion operation.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
      books: The `books` parameter in the `insert_books` function is expected to be a list of
    dictionaries, where each dictionary represents a book with its details such as title, author, genre,
    etc.

    Returns:
      The function `insert_books` is returning the result of the `insert_many` operation on the MongoDB
    collection `mng_collection`. This result will contain information about the insertion operation,
    such as the number of documents inserted and their respective IDs.
    """
    insert_result = await mng_collection.insert_many(books)
    return insert_result


async def search_book(mng_collection, query):
    """
    The function `search_book` searches for books in a collection based on a specified query.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
      query: The `query` parameter in the `search_book` function is used to specify the search criteria
    for finding books in the `mng_collection`. It is typically a dictionary object that contains
    key-value pairs representing the fields and values to search for in the collection. For example, if
    you want to search

    Returns:
      The function `search_book` is returning the result of searching the `mng_collection` for the given
    `query`.
    """
    result = await mng_collection.find_one(query)
    return result


async def find_many(mng_collection, query):
    """
    The `find_many` function asynchronously retrieves documents from a MongoDB collection based on a
    query.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
      query: The `query` parameter in the `find_many` function is used to specify the criteria for
    selecting documents from the MongoDB collection. It is a dictionary that contains the conditions
    that the documents must meet in order to be included in the result set. For example, you could use
    the `query` parameter
    """
    cursor = mng_collection.find(query)
    async for document in cursor:
        yield document


async def do_update_one(mng_collection, update_filter, update_setter):
    """
    The function `do_update_one` updates a single document in a MongoDB collection based on the provided
    filter and setter.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.
      update_filter: The `update_filter` parameter is a document that specifies the criteria to select
    the document to be updated in the MongoDB collection.
      update_setter: The `update_setter` parameter is a dictionary that specifies the fields to update
    and their new values. It is used to set or modify the values of specific fields in a document in a
    MongoDB collection when performing an update operation.

    Returns:
      The function `do_update_one` is returning the result of the `update_one` operation performed on
    the MongoDB collection specified by `mng_collection`.
    """
    result = await mng_collection.update_one(update_filter, update_setter)
    return result


async def do_delete_one(mng_collection, delete_filter):
    """
    The function `do_delete_one` deletes a single document from a MongoDB collection based on a
    specified filter.

    Args:
      mng_collection: The `mng_collection` parameter refers to a MongoDB collection object that allows you to interact with a MongoDB database. This object would provide
    methods for performing operations.

      delete_filter: The `delete_filter` parameter in the `do_delete_one` function is used to specify
    the criteria based on which a document will be deleted from the MongoDB collection. It is a
    dictionary that contains the conditions that the document must meet in order to be deleted. For
    example, if you want to delete

    Returns:
      The function `do_delete_one` is returning the result of the `delete_one` operation performed on
    the MongoDB collection specified by `mng_collection` using the provided `delete_filter`.
    """
    result = await mng_collection.delete_one(delete_filter)
    return result


async def execute_tasks():
    """
    This Python async function executes tasks related to MongoDB operations like dropping collections,
    inserting documents, and searching for books.
    """
    mongo_client = await get_mongo_client()
    if mongo_client:
        books_collection = mongo_client.bookstore.books
        collection_name = "books"
        drop_result = await drop_collection(books_collection)
        log.info("Collection dropped")

        insert_result = await insert_book(books_collection, BOOK)
        log.info(f"Document inserted with _id: {insert_result.inserted_id}")
        bulk_insert_result = await insert_books(books_collection, MANY_BOOKS)
        log.info(f"Documents inserted : {bulk_insert_result}")
        search_result = await search_book(books_collection, FIND_ONE_QUERY)
        log.info("Find one query:")
        log.info(search_result)
        log.info("Find many query:")
        async for document in find_many(books_collection, FIND_MANY_QUERY):
            log.info(document)
        updated_result = await do_update_one(
            books_collection, UDPATE_FILTER, UPDATE_SETTER
        )
        print(f"coun of updated documents: {updated_result.modified_count}")
    else:
        log.info("failed to connect to MongoDB")


def main():
    """
    Main program
    """
    asyncio.run(execute_tasks())


if __name__ == "__main__":
    main()
