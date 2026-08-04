import asyncio
from .server import run_grpc_server
from .db import init_auth_db


async def main():
    await init_auth_db()
    print("✅ Database initialized")
    await run_grpc_server()


if __name__ == "__main__":
    asyncio.run(main())