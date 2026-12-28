from app.modules.auth.enums.MessageCode import MessageCode


class RecipeSuccess(MessageCode):
    RECIPES_GENERATED = "Gợi ý món ăn thành công"
    RECIPE_DELETED = "Xoá công thức thành công"
    RECIPE_FAVORITE_UPDATED = "Cập nhật yêu thích thành công"
    RECIPE_COOKED = "Đã trừ nguyên liệu đã dùng khỏi tủ"
