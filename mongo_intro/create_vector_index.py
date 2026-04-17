"""
This module provides utilities to create and manage an Atlas Vector Search index
for a MongoDB collection. It handles connecting to the database, dropping existing
indexes, defining a new vector index model, creating the index, and polling until
the index is ready for use.
"""

import os
from dotenv import load_dotenv
from pymongo.mongo_client import MongoClient
from pymongo.operations import SearchIndexModel
import time

INDEX_DEFINITION = {
    'fields': [
        {
            'path': 'plot_embedding',
            'numDimensions': 1536,
            'similarity': 'dotProduct',
            'type': 'vector'
        },
        {'type': 'filter', 'path': 'genres'},
        {'type': 'filter', 'path': 'year'}
    ]
}

def get_uri():
    """
    Construct the MongoDB connection URI from environment variables.
    
    Returns:
        str: The fully formatted MongoDB connection URI.
    """
    db_user = os.getenv("edu_user")
    db_password = os.getenv("edu_password")
    db_name = os.getenv("edu_db_name")
    db_app_name = os.getenv("edu_db_app_name")
    db_uri = f"mongodb+srv://{db_user}:{db_password}@{db_name}/?retryWrites=true&w=majority&appName={db_app_name}"
    return db_uri


def drop_old_index(collection,index_name):
    """
    Drop an existing search index by name from the specified collection.
    
    Args:
        collection: The MongoDB collection.
        index_name (str): The name of the index to drop.
    """
    try:
        indexes = list(collection.list_search_indexes())
        if any(index.get("name") == index_name for index in indexes):
            collection.drop_search_index(index_name)
            print(f'Dropped old vector index: {index_name}')
        else:
            print(f'Index {index_name} does not exist, skipping drop.')
    except Exception as e:
        print('Old vector index drop error:', e)

def build_index_model(index_name,index_type,index_definition):
    """
    Build a SearchIndexModel object for creating an Atlas Vector Search index.
    
    Args:
        index_name (str): The name of the vector index.
        index_type (str): The type of the index (e.g., 'vectorSearch').
        index_definition (dict): The fields definition of the vector index.
        
    Returns:
        SearchIndexModel: The configured index model.
    """
    index_model = SearchIndexModel(
        name=index_name,
        type=index_type,
        definition=index_definition 
    )
    return index_model

def create_vector_index(collection,index_model):
    """
    Create a vector search index on the specified collection.
    
    Args:
        collection: The MongoDB collection.
        index_model: The configured index model.
        
    Returns:
        str: The name of the created index.
    """
    result = collection.create_search_index(model=index_model)
    print("Vector index created successfully!")
    return result

def check_index(collection,result):
    """
    Poll the collection's search indexes until the specified index is queryable.
    
    Args:
        collection: The MongoDB collection.
        result (str): The name of the index to check.
    """
    predicate = None
    if predicate is None:
        predicate = lambda index: index.get("queryable") is True
    while True:
        indices = list(collection.list_search_indexes(result)) 
        if any(predicate(index) for index in indices):
            print("Index is ready for use")
            break
        time.sleep(10)
    
    

def main():
    """
    Main function to execute the vector index creation workflow.
    Loads environment variables, establishes connection, and creates the index.
    """
    load_dotenv()
    uri = get_uri()
    client = MongoClient(uri)
    db = client["sample_mflix"]
    collection = db["embedded_movies"]
    index_name = "vector_index"
    index_type = "vectorSearch"
    drop_old_index(collection,index_name)
    index_model = build_index_model(index_name,index_type,INDEX_DEFINITION)
    result = create_vector_index(collection,index_model)
    print("Polling to check if the index is ready, This may take a few mins")
    check_index(collection,result)
    print(result + "Index is ready for use")
    client.close()
    
if __name__ == "__main__":
    main()