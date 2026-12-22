import asyncio
from pathlib import Path
from fastmcp import Client


async def main():
    async with Client(Path("server.py")) as client:
        tools = await client.list_tools()

        first = tools[0]

        print("Тип инструмента:", type(first))
        print("Доступные поля:", first.model_dump().keys())
        print("\nСхема первого инструмента:")
        print(first.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
