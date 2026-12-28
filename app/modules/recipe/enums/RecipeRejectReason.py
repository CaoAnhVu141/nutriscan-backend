from enum import StrEnum


class RecipeRejectReason(StrEnum):

    ALLERGEN = "allergen"            # chứa nguyên liệu user dị ứng
    MISSING_TOOL = "missing_tool"    # thiếu dụng cụ bắt buộc
    OVER_BUDGET = "over_budget"      # vượt ngân sách quá xa
    UNSELECTED_INGREDIENT = "unselected_ingredient"
    DIET_STYLE = "diet_style"
