from enum import Enum


class Company(Enum):
    RF_KIT = 0
    RF_POWER = 1

    def __str__(self):
        if self == self.RF_KIT:
            return "RF-KIT"
        if self == self.RF_POWER:
            return "RF-POWER GmbH"

    def getLogo(self):
        if self == self.RF_KIT:
            return "resources/rf-kit_logo_black.png"
        if self == self.RF_POWER:
            return "resources/rf-power_logo_black.png"

class Generation(Enum):

    RF2K_PLUS = 0
    RF2K_S = 1

    def display_str(self, company: Company):
        if company == Company.RF_KIT:
            return "B26 " + str(self)
        else:
            return str(self)

    def __str__(self):
        if self == self.RF2K_PLUS:
            return "RF2K+"
        if self == self.RF2K_S:
            return "RF2K-S"
        return ""