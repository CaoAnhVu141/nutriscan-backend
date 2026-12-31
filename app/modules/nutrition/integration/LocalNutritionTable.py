from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.modules.nutrition.dto.NutritionFacts import NutritionFacts
from app.modules.recipe.service.RuleEngine import RuleEngine

# Dinh dưỡng trên 100g, số liệu tham khảo USDA FoodData Central.
# Khoá đã chuẩn hoá sẵn (bỏ dấu, lowercase) để khỏi chuẩn hoá lại mỗi lần tra.
# kcal, protein, carbs, fat
NUTRITION_TABLE: dict[str, tuple[str, str, str, str]] = {
    # Thịt
    "thit bo": ("250", "26.0", "0", "15.0"),
    "thit heo": ("242", "27.0", "0", "14.0"),
    "thit ga": ("165", "31.0", "0", "3.6"),
    "thit vit": ("337", "19.0", "0", "28.0"),
    "xuc xich": ("301", "12.0", "2.0", "27.0"),
    # Hải sản
    "ca hoi": ("208", "20.0", "0", "13.0"),
    "ca thu": ("205", "19.0", "0", "13.9"),
    "tom": ("99", "24.0", "0.2", "0.3"),
    "muc": ("92", "15.6", "3.1", "1.4"),
    # Trứng, sữa
    "trung ga": ("155", "13.0", "1.1", "11.0"),
    "trung vit": ("185", "13.0", "1.4", "14.0"),
    "sua tuoi": ("61", "3.2", "4.8", "3.3"),
    "pho mai": ("402", "25.0", "1.3", "33.0"),
    "bo": ("717", "0.9", "0.1", "81.0"),
    # Tinh bột
    "com": ("130", "2.7", "28.0", "0.3"),
    "com nguoi": ("130", "2.7", "28.0", "0.3"),
    "gao": ("365", "7.1", "80.0", "0.7"),
    "bun": ("110", "1.0", "25.0", "0.1"),
    "pho": ("131", "2.5", "29.0", "0.2"),
    "mi": ("138", "4.5", "25.0", "2.1"),
    "banh mi": ("265", "9.0", "49.0", "3.2"),
    "khoai tay": ("77", "2.0", "17.0", "0.1"),
    "khoai lang": ("86", "1.6", "20.0", "0.1"),
    # Rau củ
    "ca rot": ("41", "0.9", "9.6", "0.2"),
    "ca chua": ("18", "0.9", "3.9", "0.2"),
    "hanh tay": ("40", "1.1", "9.3", "0.1"),
    "hanh la": ("32", "1.8", "7.3", "0.2"),
    "toi": ("149", "6.4", "33.0", "0.5"),
    "gung": ("80", "1.8", "18.0", "0.8"),
    "rau cai": ("25", "2.9", "4.7", "0.4"),
    "cai thao": ("16", "1.2", "3.2", "0.2"),
    "rau muong": ("19", "2.6", "3.1", "0.2"),
    "su hao": ("27", "1.7", "6.2", "0.1"),
    "bi do": ("26", "1.0", "6.5", "0.1"),
    "dau que": ("31", "1.8", "7.0", "0.2"),
    "nam": ("22", "3.1", "3.3", "0.3"),
    "dua chuot": ("15", "0.7", "3.6", "0.1"),
    "ot": ("40", "1.9", "8.8", "0.4"),
    # Đậu, hạt
    "dau hu": ("76", "8.0", "1.9", "4.8"),
    "dau phong": ("567", "26.0", "16.0", "49.0"),
    "dau xanh": ("347", "24.0", "63.0", "1.2"),
    # Gia vị, dầu
    "dau an": ("884", "0", "0", "100.0"),
    "nuoc mam": ("35", "5.1", "3.6", "0"),
    "nuoc tuong": ("53", "8.1", "4.9", "0.6"),
    "duong": ("387", "0", "100.0", "0"),
    "muoi": ("0", "0", "0", "0"),
    "tieu": ("251", "10.0", "64.0", "3.3"),
    "hat nem": ("200", "10.0", "35.0", "2.0"),
}


class LocalNutritionTable:
    """
    Nguồn tra cứu dinh dưỡng offline.

    Dùng bảng cứng thay vì gọi USDA API vì USDA không có tên tiếng Việt,
    gọi thẳng sẽ trượt gần hết. Bảng này chạy ngay, không cần key, không
    phụ thuộc mạng. OpenAI/USDA client sau này cũng phải map qua đây trước.
    """

    @staticmethod
    def lookup(ingredientName: str) -> NutritionFacts | None:
        key = RuleEngine.normalizeName(ingredientName)

        if not key:
            return None

        # Bỏ dấu làm "bò" và "bơ" đều thành "bo"; tên ngắn này không đủ
        # để quyết định dùng số liệu của bơ. Yêu cầu tên rõ ràng hơn.
        if key == "bo":
            return None

        # Khớp chính xác trước
        row = NUTRITION_TABLE.get(key)

        # Chỉ chấp nhận tên bảng là một cụm từ hoàn chỉnh trong tên nguyên liệu.
        # Không khớp ngược "cá" vào "cá hồi" hoặc khớp giữa các từ.
        if row is None:
            for tableKey, tableRow in NUTRITION_TABLE.items():
                if tableKey == "bo" and not ingredientName.strip().casefold().startswith(("bơ lạt", "bơ thực vật", "bơ động vật")):
                    continue
                if f" {tableKey} " in f" {key} ":
                    row = tableRow
                    break

        if row is None:
            return None

        calories, protein, carbs, fat = row

        return NutritionFacts(
            caloriesKcal=Decimal(calories),
            proteinG=Decimal(protein),
            carbsG=Decimal(carbs),
            fatG=Decimal(fat),
        )


LocalNutritionTableDep = Annotated[
    LocalNutritionTable,
    Depends(LocalNutritionTable),
]
