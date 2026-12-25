from app.modules.auth.enums.MessageCode import MessageCode


class PantryError(MessageCode):
    INGREDIENT_NOT_FOUND = "Không tìm thấy nguyên liệu"
    INGREDIENT_BATCH_MISMATCH = "Lô được chọn không cùng tên, đơn vị hoặc hạn sử dụng. Vui lòng kiểm tra lại."
    INGREDIENT_QUANTITY_OVERFLOW = "Tổng số lượng vượt giới hạn cho phép. Vui lòng thêm lô mới."
    KITCHEN_TOOL_NOT_FOUND = "Không tìm thấy dụng cụ nhà bếp"
    SHOPPING_ITEM_NOT_FOUND = "Không tìm thấy sản phẩm trong danh sách cần mua"
    NO_UPDATE_DATA = "Không có dữ liệu để cập nhật"
    IMAGE_REQUIRED = "Vui lòng chọn một ảnh"
    IMAGE_TOO_LARGE = "Ảnh quá lớn, tối đa 5MB"
    VISION_UNAVAILABLE = "Không nhận diện được ảnh, vui lòng thử lại sau"
