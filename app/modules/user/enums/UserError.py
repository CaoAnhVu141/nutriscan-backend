from app.modules.auth.enums.MessageCode import MessageCode


class UserError(MessageCode):
    USER_NOT_FOUND = "Không tìm thấy người dùng"
    PROFILE_NOT_FOUND = "Người dùng chưa có hồ sơ cá nhân"
    RESTRICTION_ALREADY_EXISTS = "Nguyên liệu này đã có trong danh sách hạn chế"
    CUISINE_ALREADY_EXISTS = "Loại ẩm thực này đã có trong danh sách yêu thích"
