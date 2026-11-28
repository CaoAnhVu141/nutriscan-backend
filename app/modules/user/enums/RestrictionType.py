from enum import StrEnum


class RestrictionType(StrEnum):
    ALLERGIC = "allergic"   # dị ứng - Rule Engine cấm tuyệt đối
    DISLIKED = "disliked"   # không thích - hạn chế, vẫn dùng được nếu bí
