# Deploying the RF2KS GUI

From this workspace, run `python deploy.py` to deploy to `pi@192.168.50.209` using `%USERPROFILE%\.ssh\rf2ks_ui`. Python, Git, OpenSSH, and access to the Pi are required. Run `python deploy.py --dry-run` to inspect the plan locally. Use `--target` or `--key` to override the connection settings.

The script follows the first deployment recorded on December 11, 2026. It copies the active GUI into a new directory under `/home/pi/rf-kit-gui_v200-n6mud-<version>-<id>`, uploads the current working copies of Git-tracked application files plus the version files, verifies SHA-256 checksums, and compiles the uploaded Python files with the Pi's Python. Add new application files to Git before deploying them.

Each successful activation increments the minor version, beginning with `1.0` → `1.1` → `1.2`. The script uses the larger of the local and active Pi versions as its starting point. The footer reads `rf-kit-gui_v200/VERSION`. Previewing the GUI leaves the version alone.

The Pi's `/home/pi/rf-kit-statics/gui_path.json` is switched atomically after verification. Its `start` points to the new release and `fallback` points to the previous GUI. The original configuration is saved as `gui_path.before-deploy.json` inside the new release. A remote lock serializes deployments. Failed staging directories are retained for diagnosis and do not block a retry.

Restart the GUI or reboot the Pi when ready to load the deployed version. The script follows the previous deployment's launcher switch and leaves restart timing to the operator. If the SSH connection drops during activation, inspect the Pi's `gui_path.json` and the active folder's `VERSION` before retrying. The next deployment reads the active Pi version to recover from a missed local version update.

For a manual rollback, restore the saved `gui_path.before-deploy.json` to `/home/pi/rf-kit-statics/gui_path.json`, then restart the GUI. Keep the local `VERSION` at its latest value so the next deployment continues the version sequence.
