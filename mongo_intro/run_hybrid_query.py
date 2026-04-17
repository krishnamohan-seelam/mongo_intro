"""
This module executes an Atlas Vector Search query against a MongoDB database.
It defines an aggregation pipeline with a specific query vector and filters,
connects to the database, and retrieves the matching movie documents based on
their embeddings and metadata.
"""

import os
from dotenv import load_dotenv
from pymongo.mongo_client import MongoClient
from tabulate import tabulate
from constants import STAR_WARS_EMBEDDING

## Rank fusion cannot be used on free clusters, hence deriving rank and score manually

pipeline = [
    {
        "$search": {
            "index": "hybrid-full-text-search",
            "phrase": {
                "query": "star wars",
                "path": "title"
            }
        }
    },
    { "$limit": 20 },
    { "$addFields": { "score": { "$meta": "searchScore" }, "source": "text" } },
    {
        "$setWindowFields": {
            "sortBy": { "score": -1 },
            "output": { "rank": { "$documentNumber": {} } }
        }
    },
    {
        "$unionWith": {
            "coll": "embedded_movies",
            "pipeline": [
                {
                    "$vectorSearch": {
                        "index": "hybrid-vector-search",
                        "path": "plot_embedding",
                        "queryVector": STAR_WARS_EMBEDDING,
                        "numCandidates": 100,
                        "limit": 20
                    }
                },
                { "$addFields": { "score": { "$meta": "vectorSearchScore" }, "source": "vector" } },
                {
                    "$setWindowFields": {
                        "sortBy": { "score": -1 },
                        "output": { "rank": { "$documentNumber": {} } }
                    }
                }
            ]
        }
    },
    {
        "$addFields": {
            "rrfScore": { "$divide": [1, { "$add": ["$rank", 60] }] }
        }
    },
    {
        "$group": {
            "_id": "$_id",
            "score": { "$sum": { "$multiply": ["$rrfScore", 0.5] } },
            "title": { "$first": "$title" },
            "plot": { "$first": "$plot" },
            "year": { "$first": "$year" },
            "genres": { "$first": "$genres" }
        }
    },
    { "$sort": { "score": -1 } },
    { "$limit": 10 }
]



def get_uri():
    """
    Construct the MongoDB connection URI from environment variables.
    
    Returns:
        str: The formatted MongoDB connection URI.
    """
    db_user = os.getenv("edu_user")
    db_password = os.getenv("edu_password")
    db_name = os.getenv("edu_db_name")
    db_app_name = os.getenv("edu_db_app_name")
    db_uri = f"mongodb+srv://{db_user}:{db_password}@{db_name}/?retryWrites=true&w=majority&appName={db_app_name}"
    return db_uri

def get_mongo_client():
    """
    Initialize and return a MongoDB client using the connection URI.
    
    Returns:
        MongoClient: The configured MongoDB client instance.
    """
    uri = get_uri()
    client = MongoClient(uri)
    return client

def display_results(results):
    """
    Display the search results in a formatted table.
    
    Args:
        results (list): List of search result documents.
    """
    if results:
        table_data = []
        for r in results:
            title = r.get("title", "N/A")
            year = r.get("year", "N/A")
            genres = ", ".join(r.get("genres", []))
            score = round(r.get("score", 0), 4)
            table_data.append([title, year, genres, score])
            
        print(tabulate(table_data, headers=["Title", "Year", "Genres", "Score"], tablefmt="grid"))
    else:
        print("No results found.")

def main():
    """
    Main execution function to perform an Atlas Vector Search query.
    Connects to the MongoDB database, runs the aggregation pipeline, and prints results.
    """
    load_dotenv()
    client = get_mongo_client()
    print("Querying...")
    results = list(client["sample_mflix"]["embedded_movies"].aggregate(pipeline))
    display_results(results)
    client.close()

if __name__ == "__main__":
    main()
    