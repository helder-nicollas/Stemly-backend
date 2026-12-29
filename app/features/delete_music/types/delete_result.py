from enum import Enum, auto


class DeleteResult(Enum):
    DELETED = auto()
    NOT_FOUND = auto()
    PROCESSING = auto()
