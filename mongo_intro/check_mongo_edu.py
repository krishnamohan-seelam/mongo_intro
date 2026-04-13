import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
import os

load_dotenv()


async def get_uri():
    db_user = os.getenv("edu_user")
    db_password = os.getenv("edu_password")
    db_name = os.getenv("edu_db_name")
    db_app_name = os.getenv("edu_db_app_name")
    db_uri = f"mongodb+srv://{db_user}:{db_password}@{db_name}/?retryWrites=true&w=majority&appName={db_app_name}"
    return db_uri


async def ping_server():
    uri = await get_uri()
    client = AsyncIOMotorClient(uri, server_api=ServerApi("1"))
    try:
        await client.admin.command("ping")
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(e)


def main():
    asyncio.run(ping_server())


if __name__ == "__main__":
    main()
