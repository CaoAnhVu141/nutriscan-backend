from app.common.enums.MessageCode import MessageCode


class UserError(MessageCode):
    USER_NOT_FOUND = "Không tìm thấy người dùng"
    EMAIL_ALREADY_EXISTS = "Email đã được đăng ký"
    INVALID_CREDENTIALS = "Email hoặc mật khẩu không đúng"
    ACCOUNT_DISABLED = "Tài khoản đã bị khoá"
    PASSWORD_NOT_SET = "Tài khoản này đăng nhập bằng Google, chưa đặt mật khẩu"
    OLD_PASSWORD_INCORRECT = "Mật khẩu cũ không đúng"
