from app.modules.auth.enums.MessageCode import MessageCode


class AuthSuccess(MessageCode):
    REGISTERED = "Đăng ký thành công"
    LOGGED_IN = "Đăng nhập thành công"
    TOKEN_REFRESHED = "Làm mới token thành công"
