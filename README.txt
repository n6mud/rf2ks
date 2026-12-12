RF2KS GUI: Get the code and deploy to the Pi
=================================================

Install directly from the Pi
-----------------------------
On the Pi, open a terminal and run:

    git clone https://github.com/n6mud/rf2ks.git
    cd rf2ks
    chmod +x install_pi.sh
    ./install_pi.sh

The Pi needs internet access, Git, Python 3, and permission to update
/home/pi/rf-kit-statics/gui_path.json. The public GitHub repository can be
cloned without an SSH key. The installer compiles the GUI, switches the
existing launcher to the checked-out application, and preserves its previous
start path as the fallback. Restart the GUI or reboot the Pi to load it.

To update the installation later, go to /home/pi/rf2ks and run:

    git pull --ff-only
    ./install_pi.sh

Deploy from a Windows computer
------------------------------
Install Git, Python 3, and OpenSSH. Configure SSH public-key access to
pi@192.168.50.209 using:

    %USERPROFILE%\.ssh\rf2ks_ui

Clone and deploy:

    git clone https://github.com/n6mud/rf2ks.git
    cd rf2ks
    python deploy.py

The deployment script uploads tracked GUI files, verifies SHA-256 hashes,
compiles the Python files on the Pi, preserves a fallback release, and
increments the minor version shown in the footer. Preview its plan first with:

    python deploy.py --dry-run

The Pi loads the new release after its GUI restarts. Restart the GUI or reboot
the Pi when ready. Before deploying new application files, add them to Git so
deploy.py includes them in the upload.
