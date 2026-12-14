from tkinter import StringVar, BooleanVar, IntVar
from customlogging import log
import json

from operational_interface.cat_support.supported_rig import SupportedRig
from operational_interface.cat_support.supported_manufacturer import SupportedManufacturer

from jsonFileStorageABC import JsonFileStorageABC

FTP_CONFIG_KEY = "ftp"
CUSTOM_DEVICE_NAME_KEY = "customDeviceName"
OPERATIONAL_INTERFACE_KEY = "operational_interface"
CAT_CONFIG_KEY = "cat_config"
CURSOR_KEY = "cursor"
LOW_POWER_KEY = "is_low_power"
AUDIO_OUTLAWS_BACKGROUND_KEY = "audio_outlaws_background"
UDP_CONFIG_KEY = "udp_config"
SELECTED_ANTENNAS_KEY = "selected_antennas"
SLEEP_TIMER_KEY = "sleep_timer"
DISPLAY_STATUS_KEY = "display_on"
SCALE_TYPE_KEY = "scale_type"
TCI_CONFIG_KEY = "tci_config"
CAN_POWER_KEY = "can_power"
CUSTOM_ANTENNA_NAMES_KEY = "custom_antenna_names"
TX_SET_AUTOTUNE_POWER_ABILITY_KEY = "transceiver_can_set_power_for_autotune"
AUTO_TUNE_AND_STORE_KEY = "auto_tune_and_store"
FAN_THRESHOLD_TEMPERATURE_KEY = "fan_threshold_temperatures"


class Config(JsonFileStorageABC):
    instance = None

    @classmethod
    def get_instance(cls):
        if cls.instance is None:
            #load config
            cls.instance = Config()
        return cls.instance

    def __init__(self):
        super().__init__("config.json")
        self.ftpConfig = self.load(FTP_CONFIG_KEY)
        self.savedCustomDeviceName = self.load(CUSTOM_DEVICE_NAME_KEY)
        self.customDeviceNameVar = StringVar(value=self.savedCustomDeviceName)
        self.operationalInterfaceVar = StringVar(value=self.load_with_default(OPERATIONAL_INTERFACE_KEY, 'UNIVERSAL'))
        self.catConfig = CatConfig(**self.load_with_default(CAT_CONFIG_KEY, {"rig": None, "baud_rate": None}))
        self.cursorVar = StringVar(value=self.load_with_default(CURSOR_KEY, 'none'))
        self.isLowPower = BooleanVar(value=self.load_with_default(LOW_POWER_KEY, True))
        self.audioOutlawsBackground = BooleanVar(
            value=self.load_with_default(AUDIO_OUTLAWS_BACKGROUND_KEY, True))
        self.udpConfig = self.load_with_default(UDP_CONFIG_KEY, {"port": 12060})
        self.savedSelectedAntennasPerBand = self.load_with_default(SELECTED_ANTENNAS_KEY, list(list(True for _ in range(0, 4)) for _ in range(0, 11)))
        self.selectedAntennasPerBand = two_dim_booleans_to_boolean_vars(self.savedSelectedAntennasPerBand)
        self.sleepTimerConfig = self.load_with_default(SLEEP_TIMER_KEY, {"enabled": False, "minutes": 20})
        self.displayOn = BooleanVar(value=self.load_with_default(DISPLAY_STATUS_KEY, True))
        self.scaleTypeVar = StringVar(value=self.load_with_default(SCALE_TYPE_KEY, "Standard"))
        self.tciConfig = self.load_with_default(TCI_CONFIG_KEY, {"port": 40001})
        self.canPower = self.load_with_default(CAN_POWER_KEY, {"voltage": 53.5})
        self.savedCustomAntennaNames = self.load_with_default(CUSTOM_ANTENNA_NAMES_KEY, ['ANT 1', 'ANT 2', 'ANT 3', 'ANT 4'])
        self.customAntennaNameVars = one_dim_strings_to_string_vars(self.savedCustomAntennaNames)
        self.transceiverCanSetPowerForAutotuneVar = BooleanVar(
            value=self.load_with_default(TX_SET_AUTOTUNE_POWER_ABILITY_KEY, False));
        self.fanThreshold = self.load_with_default(FAN_THRESHOLD_TEMPERATURE_KEY, {"on": 42, "off": 38})
        self.autoTuneAndStore = BooleanVar(value=self.load_with_default(AUTO_TUNE_AND_STORE_KEY, True))

    def init_json_file(self):
        config_json_data = json.loads('{"' + FTP_CONFIG_KEY + '": {"host": "access816807157.webspace-data.io", "username": "u100014070-F-rf2ksf", "password": "flash-RF2Ks" }'
                                           + CUSTOM_DEVICE_NAME_KEY + '": "RF-KIT"}')
        self.write_config_json_to_file(config_json_data)

    def saveCustomDeviceName(self):
        custom_device_name_to_save = self.customDeviceNameVar.get()
        self.save(CUSTOM_DEVICE_NAME_KEY, custom_device_name_to_save)
        self.savedCustomDeviceName = custom_device_name_to_save

    def saveOperationalInterface(self):
        self.save(OPERATIONAL_INTERFACE_KEY, self.operationalInterfaceVar.get())

    def save_cat_config(self):
        self.save(CAT_CONFIG_KEY, self.catConfig.to_dict())

    def save_cursor(self):
        self.save(CURSOR_KEY, self.cursorVar.get())

    def save_audio_outlaws_background(self):
        self.save(AUDIO_OUTLAWS_BACKGROUND_KEY, self.audioOutlawsBackground.get())

    def save_high_low_power(self):
        self.save(LOW_POWER_KEY, self.isLowPower.get())

    def save_udp_config(self):
        self.save(UDP_CONFIG_KEY, self.udpConfig)

    def save_selected_antennas(self):
        selected_antennas_per_band_to_save = two_dim_boolean_vars_to_booleans(self.selectedAntennasPerBand)
        self.save(SELECTED_ANTENNAS_KEY, selected_antennas_per_band_to_save)
        self.savedSelectedAntennasPerBand = selected_antennas_per_band_to_save

    def save_sleep_timer_config(self):
        self.save(SLEEP_TIMER_KEY, self.sleepTimerConfig)

    def save_display_status(self):
        self.save(DISPLAY_STATUS_KEY, self.displayOn.get())

    def save_scale_type(self):
        self.save(SCALE_TYPE_KEY, self.scaleTypeVar.get())

    def save_tci_config(self):
        self.save(TCI_CONFIG_KEY, self.tciConfig)

    def save_can_power(self):
        self.save(CAN_POWER_KEY, self.canPower)

    def save_custom_antenna_names(self):
        custom_names_to_save = one_dim_string_vars_to_strings(self.customAntennaNameVars)
        self.save(CUSTOM_ANTENNA_NAMES_KEY, custom_names_to_save)
        self.savedCustomAntennaNames = custom_names_to_save

    def saveTxInterfaceSettings(self):
        self.save(TX_SET_AUTOTUNE_POWER_ABILITY_KEY, self.transceiverCanSetPowerForAutotuneVar.get())

    def save_auto_tune_and_store(self):
        self.save(AUTO_TUNE_AND_STORE_KEY, self.autoTuneAndStore.get())

    def ensure_consistency_with(self, default_antennas):
        for index, default in enumerate(default_antennas):
            self.selectedAntennasPerBand[index][default].set(True)

    def save_fan_threshold_temperature(self):
        self.save(FAN_THRESHOLD_TEMPERATURE_KEY, self.fanThreshold)


def two_dim_booleans_to_boolean_vars(two_dim_booleans):
    return list(one_dim_booleans_to_boolean_vars(booleans) for booleans in two_dim_booleans)


def one_dim_booleans_to_boolean_vars(booleans):
    return list(BooleanVar(value=boolean) for boolean in booleans)


def one_dim_strings_to_string_vars(strings):
    return list(StringVar(value=string) for string in strings)


def two_dim_boolean_vars_to_booleans(two_dim_boolean_vars):
    return list(one_dim_boolean_vars_to_booleans(boolean_vars) for boolean_vars in two_dim_boolean_vars)


def one_dim_boolean_vars_to_booleans(boolean_vars):
    return list(boolean_var.get() for boolean_var in boolean_vars)


def one_dim_string_vars_to_strings(string_vars):
    return list(string_var.get() for string_var in string_vars)


class CatConfig:
    def __init__(self, *, rig, baud_rate, **_):
        try:
            self.rig = None if rig is None else SupportedRig[rig]
        except KeyError:
            log(f"WARNING: Rig {rig} not available.")
            self.rig = None

        self.baudRate = baud_rate

    @property
    def manufacturer(self):
        """Get proxied file."""
        return self.rig.manufacturer if self.rig is not None else None

    def to_dict(self):
        return {
            "rig": self.rig.name if self.rig is not None else None,
            "baud_rate": self.baudRate,
        }
