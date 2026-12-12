"""Local hardware stand-ins for the RF2KS touchscreen preview."""
from time import monotonic
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import Menu, StringVar, Tk, Toplevel, ttk

from PIL import Image

import jsonFileStorageABC
from canBus.canConnectorFactory import CanConnectorFactory, DummyCanConnector
from data import BANDS, Data
from dimensions import DIMENSIONS
from interface import InterfaceWrapper
from menu.tabs.antennaTab import Antennas
from operationalInterface import OperationalInterfaceControl
from scaleTypeSetting import ScaleTypeSetting
from themes import initThemes, useDarkTheme, useMenuTheme


class PreviewController:
    def __init__(self):
        self.errorStringVar = StringVar()
        self.currentOperationalInterfaceDisplayName = StringVar(value="UNIV")
        self.default_antennas = [0] * len(BANDS)
        self.external_antenna = False
        self.active_high = False
        self.antenna = 0
        self.auto = True
        self.bypass = False
        self.k = 0
        self.inductance = 180
        self.capacitance = 75
        self.stored = (180, 75)
        self.scene("Standby")

    def scene(self, name):
        self.tuning_until = 0
        self.tune_drive = name == "Tune ready (10 W)"
        self.operate = name in ("Operate", "Transmit", "High SWR")
        self.tx = self.tune_drive or name in ("Transmit", "High SWR")
        self.fault = name == "High SWR"

    def get_all_values(self):
        forward = 10 if self.tune_drive else (800 if self.tx else 0)
        reflected = (200 if self.fault else 8) if self.tx else 0
        swr = 3 if self.fault else 1.22
        tuner = Data.TunerState.AUTO if self.auto else Data.TunerState.MANUAL
        if monotonic() < self.tuning_until:
            tuner = (Data.TunerState.AUTO_TUNING_FROM_AUTO if self.auto
                     else Data.TunerState.AUTO_TUNING)
        elif self.tuning_until:
            self.tuning_until = 0
            self.inductance, self.capacitance = 210, 82
            if self.auto:
                self.store_tuner()
        error = Data.ErrorState.HIGH_SWR if self.fault else Data.ErrorState.NONE
        # Same field order as the controller packet decoded by Data.updateAllValues.
        return (267, 0, 53.5, 22 if self.tx else 0.4, 42 if self.tx else 29,
                0, forward, 0, 0, 0, reflected, swr, 14200000, 3, 14200000,
                self.inductance, self.capacitance, self.bypass, self.k, self.tx,
                self.tx and self.operate, BANDS.index("20m"), self.antenna, tuner.value,
                error.value, self.operate, 1, self.external_antenna)

    def get_default_antennas(self):
        return self.default_antennas.copy()

    def get_generation(self):
        return 1

    def get_company(self):
        return 0

    def get_ext_antenna_high_low_active(self):
        return self.active_high

    def set_default_antenna(self, band, antenna):
        self.default_antennas[band] = antenna

    def set_use_ext_antenna(self, enabled):
        self.external_antenna = enabled

    def set_ext_antenna_high_low_active(self, active):
        self.active_high = active

    def get_autotune_return_loss_threshold(self):
        return 15

    def get_dac_alc_output(self):
        return 0

    def set_antenna(self, antenna):
        self.antenna = antenna

    def set_operate(self):
        self.scene("Operate")

    def set_standby(self):
        self.scene("Standby")

    def reset_error_state(self):
        self.fault = False

    def set_tuner_auto(self, auto):
        self.auto = auto

    def set_tuner_bypass(self, bypass):
        self.bypass = bypass

    def set_K(self, k):
        self.k = k

    def increment_L(self, factor):
        self.inductance += factor

    def decrement_L(self, factor):
        self.inductance = max(0, self.inductance - factor)

    def increment_C(self, factor):
        self.capacitance += factor

    def decrement_C(self, factor):
        self.capacitance = max(0, self.capacitance - factor)

    def store_tuner(self):
        self.stored = (self.inductance, self.capacitance)

    def reset_tuner(self):
        self.inductance, self.capacitance = self.stored

    def autotune(self):
        self.tuning_until = monotonic() + 1.5

    def switch_operational_interface(self):
        names = ("UNIV", "CAT", "UDP", "TCI")
        current = names.index(self.currentOperationalInterfaceDisplayName.get())
        self.currentOperationalInterfaceDisplayName.set(names[(current + 1) % len(names)])

    def display_on(self):
        pass

    def display_off(self):
        pass


def run_preview(app_class):
    # The original widgets use Pillow's pre-10 name for this resampling filter.
    if not hasattr(Image, "ANTIALIAS"):
        Image.ANTIALIAS = Image.Resampling.LANCZOS

    class Preview(app_class):
        def __init__(self):
            Tk.__init__(self)
            self.tk.call("tk", "scaling", 1.0)
            self.title("RF2KS desktop preview")
            self.geometry(f"{DIMENSIONS.APP_WIDTH}x{DIMENSIONS.APP_HEIGHT}")
            self.resizable(False, False)
            controller = PreviewController()
            InterfaceWrapper.instance = controller
            OperationalInterfaceControl.operationalInterface = controller
            CanConnectorFactory.connectorInstance = DummyCanConnector()
            initThemes(self)
            useDarkTheme()
            self.menu_window = None
            menu = Menu(self)
            scenes = Menu(menu, tearoff=False)
            for name in ("Standby", "Tune ready (10 W)", "Operate", "Transmit", "High SWR"):
                scenes.add_command(label=name, command=lambda n=name: controller.scene(n))
            menu.add_cascade(label="Simulated state", menu=scenes)
            self.configure(menu=menu, background="black")
            self.columnconfigure(0, weight=1)
            self.rowconfigure(0, weight=1)
            self.container = ttk.Frame(self)
            self.container.grid(row=0, column=0, pady=(0, 20), sticky="nsew")
            self.autoTuners, self.manualTuners = [], []
            self.autoTuningTuners, self.autoTuningFromAutoTuners = [], []
            self.tuner = None
            self.initWidgets()
            self.needleScale.drawScaleAndNeedles()
            self.barScale.drawScaleAndBars()
            ScaleTypeSetting.get_instance().initialize_scale_setter(
                self.switchToScale, self.barScale, self.needleScale)
            data = Data.getInstance()
            data.register_fetch_watcher(self.update_after_fetch)
            data.start_fetching(self)

        def onMenuClicked(self):
            if self.menu_window:
                self.menu_window.lift()
                return
            window = self.menu_window = Toplevel(self)
            window.title("RF2KS preview | Antenna settings")
            window.geometry(self.geometry())
            useMenuTheme()
            window.columnconfigure(0, weight=1)
            window.rowconfigure(0, weight=1)
            Antennas(self, window)
            window.protocol("WM_DELETE_WINDOW", self.onCloseClicked)
            window.transient(self)
            window.grab_set()

        def onCloseClicked(self):
            self.menu_window.destroy()
            self.menu_window = None
            useDarkTheme()

    with TemporaryDirectory(prefix="rf2ks-preview-") as directory:
        jsonFileStorageABC.GUI_STATICS_FOLDER = directory
        Path(directory, "config.json").write_text(json.dumps({
            "customDeviceName": "RF-KIT", "ftp": {}}))
        source_root = Path(__file__).resolve().parent

        def file_snapshot():
            files = list(source_root.rglob("*.py"))
            files.extend((source_root / "resources").rglob("*"))
            files.append(source_root / "VERSION")
            return {
                str(path): (path.stat().st_mtime_ns, path.stat().st_size)
                for path in files
                if path.is_file() and "hamlib" not in path.parts
                and "__pycache__" not in path.parts
            }

        app = Preview()
        previous_files = file_snapshot()
        pending_files = None
        reload_requested = False

        def check_for_changes():
            nonlocal previous_files, pending_files, reload_requested
            try:
                current_files = file_snapshot()
            except OSError:
                app.after(500, check_for_changes)
                return
            if current_files != previous_files:
                if current_files == pending_files:
                    reload_requested = True
                    app.destroy()
                    return
                pending_files = current_files
            else:
                pending_files = None
            app.after(500, check_for_changes)

        app.after(500, check_for_changes)
        app.mainloop()

    if reload_requested:
        subprocess.Popen(
            [sys.executable, "-B", str(source_root / "main.py"), "--preview"],
            cwd=str(source_root))
