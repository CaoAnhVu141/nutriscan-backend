from app.modules.auth.enums.MessageCode import MessageCode


class TokenError(MessageCode):
    TOKEN_MISSING = "Thiếu access token"
    TOKEN_EXPIRED = "Token đã hết hạn"
    TOKEN_INVALID = "Token không hợp lệ"
    TOKEN_WRONG_TYPE = "Sai loại token"
