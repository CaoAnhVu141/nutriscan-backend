from app.modules.auth.enums.MessageCode import MessageCode


class NutritionError(MessageCode):
    INVALID_MEAL_IMAGE = "Ảnh bữa ăn không hợp lệ"
    VISION_UNAVAILABLE = "Không phân tích được ảnh bữa ăn"
    MEAL_LOG_NOT_FOUND = "Không tìm thấy bản ghi nhật ký"
    MEAL_SOURCE_REQUIRED = "Phải chọn một công thức hoặc nhập tên món"
    NO_UPDATE_DATA = "Không có dữ liệu để cập nhật"
