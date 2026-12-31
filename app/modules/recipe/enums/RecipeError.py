from app.modules.auth.enums.MessageCode import MessageCode


class RecipeError(MessageCode):
    RECIPE_NOT_FOUND = "Không tìm thấy công thức"
    EMPTY_PANTRY = "Tủ nguyên liệu đang trống, hãy thêm nguyên liệu trước khi gợi ý món"
    EMPTY_SELECTION = "Hãy chọn ít nhất một nguyên liệu còn hạn trong tủ để gợi ý món"
    INVALID_INGREDIENT_SELECTION = "Nguyên liệu đã chọn không còn trong tủ hoặc đã hết hạn, vui lòng tải lại"
    NO_RECIPE_MATCHED = "Không tìm được món phù hợp với nguyên liệu và thiết lập hồ sơ; hãy thử chọn nguyên liệu khác"
    LLM_UNAVAILABLE = "Không kết nối được dịch vụ gợi ý món, vui lòng thử lại sau"
    LLM_BAD_RESPONSE = "Dịch vụ gợi ý món trả về dữ liệu không hợp lệ"
    INVALID_COOK_INGREDIENT = "Nguyên liệu cần trừ không thuộc công thức này"
    INSUFFICIENT_PANTRY_STOCK = "Tủ không còn đủ nguyên liệu đã chọn, hãy kiểm tra lại số lượng"
    INVALID_SERVINGS = "Số khẩu phần phải từ 1 đến 20"
    INVALID_COOKING_STEP = "Bước nấu không thuộc công thức này"
    INVALID_COOKING_QUESTION = "Hãy nhập câu hỏi về bước đang nấu"
    INVALID_COOKING_IMAGE = "Ảnh món đang nấu không hợp lệ"
