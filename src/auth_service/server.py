import grpc
from dishka import make_async_container
from src.proto.auth_pb2_grpc import add_AuthServicer_to_server
from .servicer import AuthServicer
from .dependencies import AuthProvider
from .config import AuthConfig


async def run_grpc_server():
    container = make_async_container(AuthProvider())
    
    server = grpc.aio.server()
    
    servicer = AuthServicer(container)
    
    add_AuthServicer_to_server(servicer, server)
    
    port = AuthConfig.GRPC_PORT
    server.add_insecure_port(f'[::]:{port}')
    await server.start()
    
    print(f"🚀 gRPC Auth Server running on port {port}")
    
    try:
        await server.wait_for_termination()
    finally:
        await container.close()