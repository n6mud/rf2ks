RF2KS GUI: Get the code and deploy to the Pi
=================================================

Requirements
------------
Install Git, Python 3, and OpenSSH on the Windows computer. The Pi must be
reachable at 192.168.50.209, and SSH public-key access must be configured for
pi@192.168.50.209 with the key file:

    %USERPROFILE%\.ssh\rf2ks_ui

Clone the GitHub repository
---------------------------
Open PowerShell and run:

    git clone https://github.com/n6mud/rf2ks.git
    cd rf2ks

To update an existing checkout before deploying:

    git pull

Deploy to the RF2KS Pi
----------------------
From the repository folder, run:

    python deploy.py

The deployment script packages the tracked GUI source files, uploads them to
the Pi, checks SHA-256 hashes, and compiles the Python files on the Pi. On
successful deployment it switches the GUI launcher to a new release and keeps
the previous release as a fallback. Each deployment increases the minor
version, which is shown in the GUI footer.

Preview the deployment plan without connecting to the Pi:

    python deploy.py --dry-run

For a different Pi address or SSH key:

    python deploy.py --target pi@192.168.50.209 --key C:\Users\YOURNAME\.ssh\rf2ks_ui

The Pi loads the new release after its GUI restarts. Restart the GUI or reboot
the Pi when ready. To roll back, restore the saved
gui_path.before-deploy.json from the active release to
/home/pi/rf-kit-statics/gui_path.json, then restart the GUI.

Before deploying new application files, add them to Git so deploy.py includes
them in the upload.
