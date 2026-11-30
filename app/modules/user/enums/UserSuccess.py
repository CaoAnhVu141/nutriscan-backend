from app.modules.auth.enums.MessageCode import MessageCode


class UserSuccess(MessageCode):
    REGISTERED = "Đăng ký thành công"
    LOGGED_IN = "Đăng nhập thành công"
    LOGGED_OUT = "Đăng xuất thành công"
    PROFILE_UPDATED = "Cập nhật hồ sơ thành công"
    PASSWORD_CHANGED = "Đổi mật khẩu thành công"
