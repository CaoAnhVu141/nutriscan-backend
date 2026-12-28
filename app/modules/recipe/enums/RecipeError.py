from app.modules.auth.enums.MessageCode import MessageCode


class RecipeError(MessageCode):
    RECIPE_NOT_FOUND = "Không tìm thấy công thức"
    EMPTY_PANTRY = "Tủ nguyên liệu đang trống, hãy thêm nguyên liệu trước khi gợi ý món"
    NO_RECIPE_MATCHED = "Không tìm được món nào phù hợp với nguyên liệu và điều kiện hiện tại"
    LLM_UNAVAILABLE = "Không kết nối được dịch vụ gợi ý món, vui lòng thử lại sau"
    LLM_BAD_RESPONSE = "Dịch vụ gợi ý món trả về dữ liệu không hợp lệ"
    INVALID_COOK_INGREDIENT = "Nguyên liệu cần trừ không thuộc công thức này"
    INSUFFICIENT_PANTRY_STOCK = "Tủ không còn đủ nguyên liệu đã chọn, hãy kiểm tra lại số lượng"
    INVALID_SERVINGS = "Số khẩu phần phải từ 1 đến 20"
