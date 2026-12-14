from app.modules.auth.enums.MessageCode import MessageCode


class NutritionError(MessageCode):
    MEAL_LOG_NOT_FOUND = "Không tìm thấy bản ghi nhật ký"
    MEAL_SOURCE_REQUIRED = "Phải chọn một công thức hoặc nhập tên món"
    NO_UPDATE_DATA = "Không có dữ liệu để cập nhật"
