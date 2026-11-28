from enum import StrEnum

class MessageCode(StrEnum):

    @property
    def code(self) -> str:
        return self.name

    @property
    def message(self) -> str:
        return self.value