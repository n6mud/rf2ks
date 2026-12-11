from migration.bootConfig import update_boot_config_if_outdated
from migration.desktopStartScript import update_desktop_start_script_if_outdated
from migration.pythonStarter import update_python_starter_if_outdated
from migration.restartNecessity import RestartNecessity


def migrate() -> RestartNecessity:
    return max(update_boot_config_if_outdated(), update_desktop_start_script_if_outdated(),
               update_python_starter_if_outdated())
