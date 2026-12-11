import os

from appArguments import AppArguments
from customlogging import log
from constants import CURRENT_GUI_FOLDER
from jsonFileStorageABC import GUI_STATICS_FOLDER
from migration.migrationTracker import MigrationTracker
from migration.restartNecessity import RestartNecessity

CURRENT_PYTHON_STARTER_VERSION = 2
CURRENT_PYTHON_STARTER_FILE = CURRENT_GUI_FOLDER + "/.migration_resources/gui_starter_v2.py"
PYTHON_STARTER_PATH = GUI_STATICS_FOLDER + "/gui_starter.py"


def update_python_starter_if_outdated() -> RestartNecessity:
    if MigrationTracker.get_instance().pythonStarterVersion < CURRENT_PYTHON_STARTER_VERSION:
        log("updating python starter: " + str(MigrationTracker.get_instance().pythonStarterVersion) + " -> " + str(CURRENT_PYTHON_STARTER_VERSION))
        copy_command = "cp " + CURRENT_PYTHON_STARTER_FILE + " " + PYTHON_STARTER_PATH
        chown_command = "chown --reference=" + GUI_STATICS_FOLDER + " " + PYTHON_STARTER_PATH
        sync_command = "sync " + PYTHON_STARTER_PATH
        command = copy_command + " && " + chown_command + " && " + sync_command
        ret = os.system("sudo bash -c \"" + command + "\"")
        if ret == 0:
            MigrationTracker.get_instance().pythonStarterVersion = CURRENT_PYTHON_STARTER_VERSION
            MigrationTracker.get_instance().save_python_starter_version()
            return RestartNecessity.GUI_WITH_STARTER
        else:
            log("Error updating python starter: %d" % ret)
            return RestartNecessity.GUI_ONLY
    else:
        return RestartNecessity.NONE
