from app.modules.auth.enums.MessageCode import MessageCode


class PantryError(MessageCode):
    INGREDIENT_NOT_FOUND = "Không tìm thấy nguyên liệu"
    KITCHEN_TOOL_NOT_FOUND = "Không tìm thấy dụng cụ nhà bếp"
    SHOPPING_ITEM_NOT_FOUND = "Không tìm thấy sản phẩm trong danh sách cần mua"
    NO_UPDATE_DATA = "Không có dữ liệu để cập nhật"
