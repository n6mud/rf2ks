# RF2KS

![RF2KS interface mockup](rf-kit-gui_v200/resources/uimockup.png)

RF2KS is a touchscreen interface for controlling and monitoring the RF-KIT RF2K-S amplifier and tuner.

Automatic Tune & Store is enabled by default. In AUTO tuner mode and standby,
a detected 3–30 W tuning signal starts Tune & Store once per signal. Toggle it
under Menu → Settings → Tuner Interface → Automatic Tune & Store. Turning it
off leaves the button available for manual use.

## Install directly on the Raspberry Pi

Open a terminal on the Pi and run:

    git clone https://github.com/n6mud/rf2ks.git
    cd rf2ks
    chmod +x install_pi.sh
    ./install_pi.sh

The Pi needs internet access, Git, Python 3, and permission to update
`/home/pi/rf-kit-statics/gui_path.json`. The installer compiles the GUI, switches
the launcher to the cloned application, and preserves its previous start path as
the fallback. Restart the GUI or reboot the Pi to load it.

To update later:

    cd /home/pi/rf2ks
    git pull --ff-only
    ./install_pi.sh

## Deploy from Windows

Install Git, Python 3, and OpenSSH. Configure SSH key access to the Pi, then
clone and deploy:

    git clone https://github.com/n6mud/rf2ks.git
    cd rf2ks
    python deploy.py

The deploy script verifies files and Python compilation, keeps a fallback
release, and increments the minor version displayed in the GUI footer. Preview
the deployment plan with `python deploy.py --dry-run`.

## Preview on desktop

From the repository folder, run:

    cd rf-kit-gui_v200
    python main.py --preview
