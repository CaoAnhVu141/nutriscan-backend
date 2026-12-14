from app.modules.auth.enums.MessageCode import MessageCode


class RecipeError(MessageCode):
    RECIPE_NOT_FOUND = "Không tìm thấy công thức"
    EMPTY_PANTRY = "Tủ nguyên liệu đang trống, hãy thêm nguyên liệu trước khi gợi ý món"
    NO_RECIPE_MATCHED = "Không tìm được món nào phù hợp với nguyên liệu và điều kiện hiện tại"
