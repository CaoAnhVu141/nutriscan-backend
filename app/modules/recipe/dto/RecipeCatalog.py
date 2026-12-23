from app.modules.recipe.dto.RecipeCatalogResponse import RecipeCatalogItem


# Danh mục tham khảo dùng chung cho mọi tài khoản; ID ổn định và độc lập với DB.
RECIPE_CATALOG: tuple[RecipeCatalogItem, ...] = tuple(
    RecipeCatalogItem.model_validate(item)
    for item in (
        {
            "id": "trung-ca-chua", "name": "Trứng sốt cà chua",
            "description": "Món cơm nhà ấm áp, dễ làm trong ngày bận rộn.",
            "minutes": 20, "servings": 2,
            "category": ["quick", "vegetarian", "protein"],
            "ingredients": ["Trứng", "Cà chua", "Hành lá", "Dầu ăn"],
            "steps": [
                "Rửa cà chua và hành lá. Cắt cà chua thành miếng nhỏ, thái hành lá.",
                "Đánh đều trứng. Làm nóng chảo với một ít dầu rồi đảo trứng vừa chín, cho ra đĩa.",
                "Xào cà chua đến khi mềm, thêm trứng vào đảo nhẹ và nêm theo khẩu vị.",
            ], "tone": "peach",
        },
        {
            "id": "rau-cu-xao", "name": "Rau củ xào tỏi",
            "description": "Giòn tươi, nhẹ bụng và dễ biến tấu theo đồ trong tủ.",
            "minutes": 15, "servings": 2,
            "category": ["quick", "vegetarian"],
            "ingredients": ["Cà rốt", "Bông cải xanh", "Tỏi", "Dầu ăn"],
            "steps": [
                "Rửa rau củ, cắt miếng vừa ăn và băm tỏi.",
                "Phi tỏi thơm trong chảo nóng, cho cà rốt vào đảo trước.",
                "Thêm bông cải, đảo vừa chín tới và nêm theo khẩu vị.",
            ], "tone": "sage",
        },
        {
            "id": "ga-ap-chao", "name": "Ức gà áp chảo",
            "description": "Bữa chính gọn gàng, hợp khi muốn thêm đạm.",
            "minutes": 25, "servings": 2,
            "category": ["protein"],
            "ingredients": ["Ức gà", "Tỏi", "Dầu ăn", "Tiêu"],
            "steps": [
                "Lau khô ức gà, ướp tỏi và tiêu theo khẩu vị.",
                "Làm nóng chảo với ít dầu, áp chảo hai mặt đến khi chín hoàn toàn.",
                "Để thịt nghỉ vài phút rồi cắt lát và dùng cùng rau.",
            ], "tone": "gold",
        },
        {
            "id": "canh-bi-do", "name": "Canh bí đỏ thịt bằm",
            "description": "Bát canh ngọt dịu cho bữa cơm gia đình.",
            "minutes": 30, "servings": 3,
            "category": ["protein"],
            "ingredients": ["Bí đỏ", "Thịt heo", "Hành lá"],
            "steps": [
                "Gọt bí đỏ và cắt miếng vừa ăn; sơ chế thịt bằm.",
                "Đun nước sôi, cho thịt vào nấu chín và vớt bọt.",
                "Thêm bí đỏ, nấu đến khi mềm; nêm và rắc hành lá.",
            ], "tone": "peach",
        },
        {
            "id": "dau-hu-nam", "name": "Đậu hũ xào nấm",
            "description": "Vị thanh, đậm đà vừa đủ cho bữa ăn nhẹ.",
            "minutes": 20, "servings": 2,
            "category": ["quick", "vegetarian"],
            "ingredients": ["Đậu hũ", "Nấm", "Hành lá", "Dầu ăn"],
            "steps": [
                "Cắt đậu hũ thành miếng, rửa sạch nấm và thái hành lá.",
                "Áp chảo đậu hũ đến khi vàng nhẹ, cho nấm vào đảo chín.",
                "Nêm theo khẩu vị và thêm hành lá trước khi tắt bếp.",
            ], "tone": "sage",
        },
        {
            "id": "com-chien-trung", "name": "Cơm chiên trứng",
            "description": "Tận dụng cơm nguội thành một bữa nhanh ngon.",
            "minutes": 15, "servings": 2,
            "category": ["quick", "vegetarian"],
            "ingredients": ["Cơm", "Trứng", "Hành lá", "Dầu ăn"],
            "steps": [
                "Đánh trứng và thái nhỏ hành lá.",
                "Làm nóng chảo, đảo trứng rồi cho cơm vào rang tơi.",
                "Nêm theo khẩu vị và thêm hành lá trước khi dùng.",
            ], "tone": "gold",
        },
    )
)
