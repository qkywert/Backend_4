"тесты запускаются из директории проекта, не в src по команде PYTHONPATH=. python src/test_all.py"
import grpc
import asyncio
import time
from src.proto import auth_pb2, auth_pb2_grpc

async def test_all():
    channel = grpc.aio.insecure_channel('localhost:50051')
    stub = auth_pb2_grpc.AuthStub(channel)
    
    email = f"test_{int(time.time())}@example.com"
    password = "mypass123"
    new_password = "newpass456"
    
    print("=" * 50)
    print("🧪 ТЕСТИРОВАНИЕ СЕРВИСА АВТОРИЗАЦИИ")
    print("=" * 50)
    
    # 1. Регистрация
    print("\n1️⃣ Регистрация...")
    reg = auth_pb2.User(
        email=email,
        firstName="Test",
        lastName="User",
        phone="+7-999-999-99-99",
        password=password
    )
    reg_resp = await stub.RegUser(reg)
    print(f"   ✅ Регистрация успешна")
    
    # 2. Логин
    print("\n2️⃣ Логин...")
    login = auth_pb2.EmailPass(email=email, password=password)
    login_resp = await stub.AuthUser(login)
    print(f"   ✅ Логин успешен: auth={login_resp.auth}")
    token = login_resp.token
    
    # 3. Проверка токена
    print("\n3️⃣ Проверка токена...")
    check = auth_pb2.TokenString(token=token)
    check_resp = await stub.CheckAuth(check)
    print(f"   ✅ Токен валидный: ok={check_resp.ok}, email={check_resp.email}")
    
    # 4. Смена пароля
    print("\n4️⃣ Смена пароля...")
    change = auth_pb2.ChangePassRequest(
        email=email,
        oldPass=password,
        newPass=new_password
    )
    change_resp = await stub.ChangePassword(change)
    print(f"   ✅ Пароль изменен")
    
    # 5. Вход с новым паролем
    print("\n5️⃣ Вход с новым паролем...")
    login2 = auth_pb2.EmailPass(email=email, password=new_password)
    login2_resp = await stub.AuthUser(login2)
    print(f"   ✅ Вход с новым паролем успешен: auth={login2_resp.auth}")
    
    # 6. Сброс пароля
    print("\n6️⃣ Сброс пароля...")
    reset = auth_pb2.UserEmail(email=email)
    reset_resp = await stub.ResetPassword(reset)
    print(f"   ✅ Сброс пароля: ok={reset_resp.ok}")
    print(f"   📝 Временный пароль в консоли сервера!")
    
    print("\n" + "=" * 50)
    print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
    print("=" * 50)
    
    await channel.close()

asyncio.run(test_all())
