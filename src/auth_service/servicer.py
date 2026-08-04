import grpc
from dishka import AsyncContainer
from src.proto import auth_pb2, auth_pb2_grpc
from .services.auth_service import AuthService


class AuthServicer(auth_pb2_grpc.AuthServicer):
    def __init__(self, container: AsyncContainer):
        self._container = container

    async def RegUser(self, request, context):
        async with self._container() as request_container:
            auth_service = await request_container.get(AuthService)
            
            token, success, message = await auth_service.register(
                email=request.email,
                first_name=request.firstName,
                last_name=request.lastName,
                phone=request.phone,
                password=request.password
            )
            if success:
                return auth_pb2.TokenString(token=token)
            context.set_code(grpc.StatusCode.ALREADY_EXISTS)
            context.set_details(message)
            return auth_pb2.TokenString()

    async def AuthUser(self, request, context):
        async with self._container() as request_container:
            auth_service = await request_container.get(AuthService)
            
            token, success, message = await auth_service.login(
                email=request.email,
                password=request.password
            )
            return auth_pb2.AuthResp(token=token, auth=success)

    async def ChangePassword(self, request, context):
        async with self._container() as request_container:
            auth_service = await request_container.get(AuthService)
            
            token, success, message = await auth_service.change_password(
                email=request.email,
                old_pass=request.oldPass,
                new_pass=request.newPass
            )
            if not success:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details(message)
            return auth_pb2.TokenString(token=token)

    async def ResetPassword(self, request, context):
        async with self._container() as request_container:
            auth_service = await request_container.get(AuthService)
            
            success, message = await auth_service.reset_password(
                email=request.email
            )
            return auth_pb2.AuthStatus(ok=success, email=message)

    async def CheckAuth(self, request, context):
        async with self._container() as request_container:
            auth_service = await request_container.get(AuthService)
            
            valid, email, user_id = await auth_service.check_auth(
                token=request.token
            )
            return auth_pb2.AuthStatus(ok=valid, email=email)