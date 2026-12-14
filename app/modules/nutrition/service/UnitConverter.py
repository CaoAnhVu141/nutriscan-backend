from decimal import Decimal

from app.modules.recipe.service.RuleEngine import RuleEngine

# Đơn vị khối lượng / thể tích quy thẳng ra gram.
# Chất lỏng nấu ăn coi như tỉ trọng 1 cho đơn giản.
WEIGHT_UNITS: dict[str, Decimal] = {
    "g": Decimal("1"),
    "gam": Decimal("1"),
    "gram": Decimal("1"),
    "kg": Decimal("1000"),
    "lang": Decimal("100"),
    "ml": Decimal("1"),
    "l": Decimal("1000"),
    "lit": Decimal("1000"),
}

# Đơn vị đếm: cần biết 1 cái nặng bao nhiêu gram.
DEFAULT_PIECE_GRAM: dict[str, Decimal] = {
    "qua": Decimal("100"),
    "trai": Decimal("100"),
    "cu": Decimal("80"),
    "cai": Decimal("80"),
    "con": Decimal("200"),
    "mieng": Decimal("30"),
    "lat": Decimal("15"),
    "bo": Decimal("50"),
    "nhanh": Decimal("10"),
    "tep": Decimal("5"),
    "chen": Decimal("150"),
    "bat": Decimal("250"),
    "to": Decimal("350"),
    "ly": Decimal("200"),
    "coc": Decimal("200"),
    "muong": Decimal("15"),
    "thia": Decimal("5"),
    "nhum": Decimal("20"),
    "it": Decimal("10"),
}

# Nguyên liệu có trọng lượng riêng khác hẳn mặc định.
# Khoá: (tên đã chuẩn hoá, đơn vị đã chuẩn hoá)
PIECE_GRAM_OVERRIDE: dict[tuple[str, str], Decimal] = {
    ("trung ga", "qua"): Decimal("55"),
    ("trung vit", "qua"): Decimal("70"),
    ("ca chua", "qua"): Decimal("120"),
    ("hanh tay", "cu"): Decimal("110"),
    ("ca rot", "cu"): Decimal("80"),
    ("khoai tay", "cu"): Decimal("150"),
    ("khoai lang", "cu"): Decimal("130"),
    ("toi", "tep"): Decimal("5"),
    ("hanh la", "bo"): Decimal("50"),
    ("ot", "qua"): Decimal("5"),
    ("com", "chen"): Decimal("150"),
    ("com nguoi", "chen"): Decimal("150"),
    ("dau an", "muong"): Decimal("14"),
    ("nuoc mam", "muong"): Decimal("18"),
}

# Nguyên liệu không ghi số lượng (LLM hay để trống) thì đoán một lượng
# vừa phải, còn hơn bỏ qua hoàn toàn làm calo tụt vô lý.
FALLBACK_GRAM = Decimal("50")


class UnitConverter:
    """Quy đổi 'số lượng + đơn vị' của người Việt về gram."""

    @staticmethod
    def toGram(
        quantity: Decimal | None,
        unit: str | None,
        ingredientName: str,
    ) -> Decimal | None:
        """
        Trả về khối lượng gram, hoặc None nếu không đoán nổi.
        None nghĩa là nguyên liệu bị bỏ qua khi tính dinh dưỡng.
        """
        if quantity is None or quantity <= 0:
            return FALLBACK_GRAM if unit is None else None

        if unit is None:
            return FALLBACK_GRAM

        unitKey = RuleEngine.normalizeName(unit)
        nameKey = RuleEngine.normalizeName(ingredientName)

        if unitKey in WEIGHT_UNITS:
            return quantity * WEIGHT_UNITS[unitKey]

        override = PIECE_GRAM_OVERRIDE.get((nameKey, unitKey))
        if override is not None:
            return quantity * override

        if unitKey in DEFAULT_PIECE_GRAM:
            return quantity * DEFAULT_PIECE_GRAM[unitKey]

        return None
