from app.modules.auth.enums.MessageCode import MessageCode


class AuthError(MessageCode):
    EMAIL_ALREADY_EXISTS = "Email đã được đăng ký"
    GOOGLE_EMAIL_ALREADY_EXISTS = "Email này đã được đăng ký bằng phương thức khác. Vui lòng sử dụng cách đăng nhập ban đầu."
    INVALID_CREDENTIALS = "Email hoặc mật khẩu không đúng"
    ACCOUNT_DISABLED = "Tài khoản đã bị khoá"
    PASSWORD_NOT_SET = "Tài khoản này đăng nhập bằng Google, chưa đặt mật khẩu"
    INVALID_GOOGLE_TOKEN = "Xác thực Google thất bại"
    GOOGLE_EMAIL_NOT_VERIFIED = "Email Google chưa được xác minh"
