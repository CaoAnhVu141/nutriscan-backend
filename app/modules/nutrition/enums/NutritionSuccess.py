from app.modules.auth.enums.MessageCode import MessageCode


class NutritionSuccess(MessageCode):
    MEAL_LOGGED = "Đã ghi vào nhật ký"
    MEAL_LOG_UPDATED = "Cập nhật nhật ký thành công"
    MEAL_LOG_DELETED = "Xoá khỏi nhật ký thành công"
