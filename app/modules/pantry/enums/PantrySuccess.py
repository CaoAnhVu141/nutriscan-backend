from app.modules.auth.enums.MessageCode import MessageCode


class PantrySuccess(MessageCode):
    INGREDIENT_CREATED = "Thêm nguyên liệu thành công"
    INGREDIENT_UPDATED = "Cập nhật nguyên liệu thành công"
    INGREDIENT_DELETED = "Xoá nguyên liệu thành công"

    KITCHEN_TOOL_CREATED = "Thêm dụng cụ thành công"
    KITCHEN_TOOL_UPDATED = "Cập nhật dụng cụ thành công"
    KITCHEN_TOOL_DELETED = "Xoá dụng cụ thành công"

    SHOPPING_ITEM_CREATED = "Thêm vào danh sách cần mua thành công"
    SHOPPING_ITEM_UPDATED = "Cập nhật sản phẩm thành công"
    SHOPPING_ITEM_DELETED = "Xoá sản phẩm thành công"
    INGREDIENTS_SCANNED = "Nhận diện nguyên liệu thành công"
    INGREDIENTS_BULK_CREATED = "Thêm nguyên liệu vào tủ thành công"
