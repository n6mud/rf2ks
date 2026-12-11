import os

from appArguments import AppArguments
from customlogging import log
from constants import CURRENT_GUI_FOLDER
from migration.migrationTracker import MigrationTracker
from migration.restartNecessity import RestartNecessity

CURRENT_DESKTOP_START_SCRIPT_VERSION = 4
CURRENT_DESKTOP_START_SCRIPT_FILE = CURRENT_GUI_FOLDER + "/.migration_resources/start_gui_v4.sh"
CURRENT_DESKTOP_START_SCRIPT_FILE_DEBUG = CURRENT_GUI_FOLDER + "/.migration_resources/start_gui_v4-D.sh"
TARGET_FOLDER = "/home/pi/Desktop"
DESKTOP_START_SCRIPT_PATH = TARGET_FOLDER + "/start_gui.sh"
DESKTOP_START_SCRIPT_BACKUP_PATH = TARGET_FOLDER + "/.start_gui.sh.bak"


def update_desktop_start_script_if_outdated() -> RestartNecessity:
    if MigrationTracker.get_instance().desktopStartScriptVersion < CURRENT_DESKTOP_START_SCRIPT_VERSION:
        log("updating desktop start script: " + str(MigrationTracker.get_instance().desktopStartScriptVersion) + " -> " + str(CURRENT_DESKTOP_START_SCRIPT_VERSION))
        new_start_script_file = CURRENT_DESKTOP_START_SCRIPT_FILE_DEBUG if AppArguments.get_instance().debugMode else CURRENT_DESKTOP_START_SCRIPT_FILE
        # It is necessary to move the currently running bash script first, so that it keeps its inode and the inode is not re-used by the copied file.
        # This would lead to unexpected behaviour because bash jumps to the middle of the new file during execution of the old file
        move_command = "mv " + DESKTOP_START_SCRIPT_PATH + " " + DESKTOP_START_SCRIPT_BACKUP_PATH
        copy_command = "cp " + new_start_script_file + " " + DESKTOP_START_SCRIPT_PATH
        chown_command = "chown --reference=" + TARGET_FOLDER + " " + DESKTOP_START_SCRIPT_BACKUP_PATH + " " + DESKTOP_START_SCRIPT_PATH
        command = move_command + " && " + copy_command + " && " + chown_command + " && sync"
        ret = os.system("sudo bash -c \"" + command + "\"")
        if ret == 0:
            MigrationTracker.get_instance().desktopStartScriptVersion = CURRENT_DESKTOP_START_SCRIPT_VERSION
            MigrationTracker.get_instance().save_desktop_start_script_version()
            return RestartNecessity.GUI_WITH_STARTER
        else:
            log("Error updating desktop start script: %d" % ret)
            return RestartNecessity.GUI_ONLY
    else:
        return RestartNecessity.NONE
