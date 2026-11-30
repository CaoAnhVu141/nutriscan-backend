from app.modules.auth.enums.MessageCode import MessageCode


class AuthError(MessageCode):
    EMAIL_ALREADY_EXISTS = "Email đã được đăng ký"
    INVALID_CREDENTIALS = "Email hoặc mật khẩu không đúng"
    ACCOUNT_DISABLED = "Tài khoản đã bị khoá"
    PASSWORD_NOT_SET = "Tài khoản này đăng nhập bằng Google, chưa đặt mật khẩu"
