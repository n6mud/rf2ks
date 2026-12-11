from enum import IntEnum


class RestartNecessity(IntEnum):
    NONE = 0
    GUI_ONLY = 1
    GUI_WITH_STARTER = 2
    RASPI = 3
