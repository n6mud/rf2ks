from enum import Enum


class SupportedManufacturer(Enum):
    ADAT = ("ADAT by HB9CBU")
    ALINCO = ("Alinco")
 #   BARRETT = ("Barrett")
    ELAD = ("Elad")
    ELECRAFT = ("Elecraft")
    FLEXRADIO = ("Flexradio")
    ICOM = ("Icom")
    KENWOOD = ("Kenwood")
    HILBERLING = ("Hilberling")
    HPSDR = ("HPSDR")
    TENTEC = ("TenTec")
    YAESU = ("Yaesu")
    MICROHAM = ("microHAM")

    def __init__(self, display_name):
        self.displayName = display_name
        self.supportedRigs = []

    @classmethod
    def by_display_name(cls):
        return dict([(man.displayName, man) for man in sorted(list(SupportedManufacturer), key=lambda m: m.displayName)])
