import json

from customlogging import log
from jsonFileStorageABC import JsonFileStorageABC


RASPI_BOOT_CONFIG_VERSION_KEY = "raspi_boot_config_version"
DESKTOP_START_SCRIPT_VERSION_KEY = "desktop_start_script_version"
PYTHON_STARTER_VERSION_KEY = "python_starter_version"


class MigrationTracker(JsonFileStorageABC):

    instance = None

    @classmethod
    def get_instance(cls):
        if cls.instance is None:
            # load migration status
            cls.instance = MigrationTracker()
        return cls.instance

    def __init__(self):
        super().__init__(".migration.json")
        self.raspiBootConfigVersion = self.load_with_default(RASPI_BOOT_CONFIG_VERSION_KEY, 1)
        self.desktopStartScriptVersion = self.load_with_default(DESKTOP_START_SCRIPT_VERSION_KEY, 1)
        self.pythonStarterVersion = self.load_with_default(PYTHON_STARTER_VERSION_KEY, 1)

    def save_raspi_boot_config_version(self):
        self.save(RASPI_BOOT_CONFIG_VERSION_KEY, self.raspiBootConfigVersion)

    def save_desktop_start_script_version(self):
        self.save(DESKTOP_START_SCRIPT_VERSION_KEY, self.desktopStartScriptVersion)

    def save_python_starter_version(self):
        self.save(PYTHON_STARTER_VERSION_KEY, self.pythonStarterVersion)

    def init_json_file(self):
        from config import Config
        Config.get_instance().remove_after_value_callback(RASPI_BOOT_CONFIG_VERSION_KEY, self.init_tracking_file)

    def init_tracking_file(self, raspi_boot_config_version):
        log("init migration tracking file... boot config version: " + str(raspi_boot_config_version))
        if raspi_boot_config_version is None:
            raspi_boot_config_version = 1
        config_json_data = json.loads('{"' + RASPI_BOOT_CONFIG_VERSION_KEY + '": ' + str(raspi_boot_config_version) + '}')
        self.write_config_json_to_file(config_json_data)

