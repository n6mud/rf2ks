import os

from customlogging import log
from constants import CURRENT_GUI_FOLDER
from migration.migrationTracker import MigrationTracker
from migration.restartNecessity import RestartNecessity

CURRENT_RASPI_BOOT_CONFIG_VERSION = 2
CURRENT_RASPI_BOOT_CONFIG_FILE = CURRENT_GUI_FOLDER + "/.migration_resources/config_v2.txt"
TARGET_FOLDER = "/boot"
RASPI_BOOT_CONFIG_PATH = TARGET_FOLDER + "/config.txt"


def update_boot_config_if_outdated() -> RestartNecessity:
    if MigrationTracker.get_instance().raspiBootConfigVersion < CURRENT_RASPI_BOOT_CONFIG_VERSION:
        log("updating boot config: " + str(MigrationTracker.get_instance().raspiBootConfigVersion) + " -> " + str(CURRENT_RASPI_BOOT_CONFIG_VERSION))
        copy_command = "cp " + CURRENT_RASPI_BOOT_CONFIG_FILE + " " + RASPI_BOOT_CONFIG_PATH
        chown_command = "chown --reference=" + TARGET_FOLDER + " " + RASPI_BOOT_CONFIG_PATH
        sync_command = "sync " + RASPI_BOOT_CONFIG_PATH
        command = copy_command + " && " + chown_command + " && " + sync_command
        ret = os.system("sudo bash -c \"" + command + "\"")
        if ret == 0:
            MigrationTracker.get_instance().raspiBootConfigVersion = CURRENT_RASPI_BOOT_CONFIG_VERSION
            MigrationTracker.get_instance().save_raspi_boot_config_version()
            return RestartNecessity.RASPI
        else:
            log("Error updating boot config: %d" % ret)
            return RestartNecessity.GUI_ONLY
    else:
        return RestartNecessity.NONE
