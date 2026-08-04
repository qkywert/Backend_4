from fastapi.responses import JSONResponse
from src.proto.auth_pb2 import TokenString
from src.proto.auth_pb2_grpc import AuthStub
from starlette.middleware.base import BaseHTTPMiddleware


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        public_paths = {
            "/",
            "/api/v1/",
            "/api/v1",
            "/api/v1/openapi.json",
            "/api/v1/auth",
            "/api/v1/register",
            "/api/v1/reset",
        }

        if request.url.path in public_paths:
            return await call_next(request)

        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401, content={"detail": "Missing Authorization header"}
            )

        token = auth_header.split(" ")[1]

        try:
            container = request.state.dishka_container
            stub = await container.get(AuthStub)
            response = await stub.CheckAuth(TokenString(token=token))

            if not response.ok:
                return JSONResponse(
                    status_code=401, content={"detail": "Invalid token"}
                )

            request.state.user = response.email

        except Exception as e:
            return JSONResponse(
                status_code=401, content={"detail": f"Auth check failed: {str(e)}"}
            )

        return await call_next(request)
