import asyncio
from fastmcp import Client


async def main():
    async with Client("server.py") as client:
        tools = await client.list_tools()

        print(f"\nНайдено инструментов: {len(tools)}")

        for tool in tools:
            description = tool.description or "Без описания"
            print(f"- {tool.name}: {description[:100]}")


if __name__ == "__main__":
    asyncio.run(main())
