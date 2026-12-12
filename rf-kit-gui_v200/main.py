
if __name__ == "__main__":
    import os
    import sys
    from tkinter import ttk, Tk, FALSE, Canvas

    preview_mode = "--preview" in sys.argv
    if not preview_mode:
        from localUpdateScreen import LocalUpdateScreen
        from menu.menu import Menu
        from rest_server.restServer import RestServerSupport
        from restartScreen import RestartScreen, RestartMessage
        from updateInProgress import UpdateInProgress
        from migration.migrator import migrate
        from migration.restartNecessity import RestartNecessity
        from migration.desktopStartScript import DESKTOP_START_SCRIPT_PATH

    from canBus.canConnectorFactory import CanConnectorFactory
    from config import Config
    from cursorSetting import CursorSetting
    from customlogging import log, log_exc
    from app_version import get_version
    from data import Data, ControllerVersionException
    from dimensions import DIMENSIONS
    from displaySetting import DisplaySetting
    from interface import InterfaceWrapper
    from main_screen.operating_buttons import OperateStandbyButton, ResetButton
    from main_screen.scale import NeedleScale, BarScale, Scale
    from main_screen.status import StatusBar
    from main_screen.tuners import NoTuner, Tuner, ManualTuner
    from operationalInterface import OperationalInterfaceControl
    from scaleTypeSetting import ScaleTypeSetting
    from sleepTimer import SleepTimer
    import themes
    from themes import initThemes, useDarkTheme, useMenuTheme


    class DashboardPanel(ttk.Frame):
        def __init__(self, parent, fill="#121b24"):
            self.fill = fill
            super().__init__(parent, style="DashboardPanel.TFrame")
            self.border = Canvas(self, background="#0A1015", highlightthickness=0,
                                 borderwidth=0)
            self.border.place(x=0, y=0, relwidth=1, relheight=1)
            self.tk.call("lower", str(self.border))
            self.border.bind("<Configure>", self.draw_border)

        def draw_border(self, event):
            from PIL import Image, ImageDraw, ImageTk
            if event.width < 20 or event.height < 20:
                return
            image = Image.new("RGB", (event.width, event.height), "#0A1015")
            draw = ImageDraw.Draw(image)
            # Pillow on the Pi predates rounded_rectangle.
            for inset, color in ((1, "#8195a3"), (3, self.fill)):
                radius = 11 - inset
                right = event.width - inset - 1
                bottom = event.height - inset - 1
                for x in (inset, right - 2 * radius):
                    for y in (inset, bottom - 2 * radius):
                        draw.ellipse((x, y, x + 2 * radius, y + 2 * radius), fill=color)
                draw.rectangle((inset + radius, inset, right - radius, bottom), fill=color)
                draw.rectangle((inset, inset + radius, right, bottom - radius), fill=color)
            self.border_image = ImageTk.PhotoImage(image)
            self.border.delete("panel")
            self.border.create_image(0, 0, image=self.border_image, anchor="nw", tags="panel")
            self.border.tag_lower("panel")

    class Antennas(ttk.Frame):

        def __init__(self, container):
            super().__init__(container, padding=(10, 0))

            self.rowconfigure(0, weight=1)
            self.columnconfigure(0, weight=1)
            self.antenna_container = None
            self.external_antenna_container = None
            self.antennaButtons = list()
            self.createAntenna()
            self.update_antenna_buttons()

        def createAntenna(self):
            self.antenna_container = ttk.Frame(self)
            self.antenna_container.grid(row=0, column=0, sticky="nwes")
            self.antenna_container.rowconfigure(0, weight=1)
            self.antenna_container.columnconfigure(0, weight=1)

            for i in range(0, 4):
                self.antenna_container.columnconfigure(i, weight=1, uniform='fred')
                antenna_button = ttk.Radiobutton(self.antenna_container, variable=Data.getInstance().vars.curAntenna,
                                                 value=i,
                                                 textvariable=Config.get_instance().customAntennaNameVars[i],
                                                 image=themes.antenna_button_icon, compound="left",
                                                 style="Antenna.Toolbutton",
                                                 command=self.on_antenna_clicked)
                antenna_button.grid(row=0, column=i, padx=5, sticky="nwes")
                self.antennaButtons.append(antenna_button)

            self.external_antenna_container = ttk.Frame(self)
            self.external_antenna_container.columnconfigure(1, weight=1)
            self.external_antenna_container.rowconfigure(0, weight=1)
            self.external_antenna_container.grid(row=0, column=0, sticky="nwes")
            ext_antenna_buttonlike_frame = ttk.Frame(self.external_antenna_container, padding=(20, 5),
                                                     style="Selected.Antenna.Toolbutton.TFrame")
            ext_antenna_buttonlike_frame.grid(row=0, column=0, padx=5)
            ttk.Label(ext_antenna_buttonlike_frame, text='External Antenna',
                      style="Antenna.Toolbutton.TLabel").grid(row=0, column=0)
            ttk.Label(ext_antenna_buttonlike_frame, textvariable=Data.getInstance().vars.curExtAntennaNumberString,
                      style="Selected.Antenna.Toolbutton.TLabel").grid(row=0, column=1, padx=(20, 0))

        def is_antenna_change_allowed(self):
            return not (
                        Data.getInstance().PTT or Data.getInstance().tunerState == Data.TunerState.AUTO_TUNING or Data.getInstance().tunerState == Data.TunerState.AUTO_TUNING_FROM_AUTO)

        def simulate_on_antenna_clicked(self, antenna_index):
            Data.getInstance().vars.curAntenna.set(antenna_index)
            return self.on_antenna_clicked()

        def on_antenna_clicked(self):
            if not self.is_antenna_change_allowed():
                return False
            new_antenna = Data.getInstance().vars.curAntenna.get()
            InterfaceWrapper.getInstance().set_antenna(new_antenna)
            Data.getInstance().defaultAntennas[Data.getInstance().curBand] = new_antenna
            return True

        def update_antenna_buttons(self):
            if Data.getInstance().useExternalAntenna:
                self.antenna_container.lower(self.external_antenna_container)
            else:
                self.antenna_container.lift(self.external_antenna_container)
                selected_antennas = Config.get_instance().selectedAntennasPerBand[Data.getInstance().curBand]
                for i, antenna_is_selected in enumerate(selected_antennas):
                    if antenna_is_selected.get():
                        self.antennaButtons[i].configure(state='!disabled')
                    else:
                        self.antennaButtons[i].configure(state='disabled')


    class HardwareStatistics(ttk.Frame):

        def __init__(self, container):
            super().__init__(container, padding=(13, 3))

            self.rowconfigure(0, weight=1)
            readings = Data.getInstance().vars
            fields = (
                ("Band", readings.curBand, 3),
                ("Temp", readings.temperature, 4),
                ("Voltage", readings.voltage, 4),
                ("Amps", readings.current, 3),
                ("Frequency", readings.f_m, 5),
            )
            for column, (label, variable, weight) in enumerate(fields):
                self.columnconfigure(column, weight=weight, uniform="reading")
                cell = ttk.Frame(self, style="Reading.TFrame")
                cell.grid(row=0, column=column, padx=2, sticky="nsew")
                cell.columnconfigure(0, weight=1)
                cell.rowconfigure(0, weight=1)
                cell.rowconfigure(1, weight=1)
                ttk.Label(cell, text=label, style="Caption.Reading.TLabel").grid(
                    row=0, column=0, sticky="s")
                ttk.Label(cell, textvariable=variable, style="Value.Reading.TLabel").grid(
                    row=1, column=0, sticky="n")


    class DeviceName(ttk.Frame):

        def __init__(self, container):
            super().__init__(container, padding=(20, 2), style="Dashboard.TFrame")

            self.rowconfigure(0, weight=1)
            self.columnconfigure(0, weight=1)

            self.createDeviceName()
            self.driveLabel = ttk.Label(self, style="Drive.TLabel")
            self.driveLabel.grid(row=0, column=1, padx=(12, 0), sticky="w")
            self.lowDriveSetting = Config.get_instance().isLowPower
            self.driveTrace = self.lowDriveSetting.trace_add("write", self.updateDriveLabel)
            self.updateDriveLabel()

        def updateDriveLabel(self, *args):
            self.driveLabel.configure(
                text="High Drive" if self.lowDriveSetting.get() else "Low Drive")

        def destroy(self):
            self.lowDriveSetting.trace_remove("write", self.driveTrace)
            super().destroy()

        def createDeviceName(self):
            ttk.Label(self, textvariable=Data.getInstance().vars.deviceName, anchor="sw", style="Device.TLabel") \
                .grid(row=0, column=0, sticky="wnes")


    class VersionAndCopyright(ttk.Frame):

        def __init__(self, container):
            super().__init__(container)
            self.rowconfigure(0, weight=1)
            self.columnconfigure(0, weight=1)

            self.createLabel()

        def createLabel(self):
            ttk.Label(self, text="Version " + get_version(), pad=(10, 10), anchor="e",
                      style="VersionAndCopyright.TLabel") \
                .grid(row=0, column=0, sticky="wnes")


    class App(Tk):

        def init_controller(self):
            if Config.get_instance().isLowPower.get():
                InterfaceWrapper.getInstance().setHighLowPower(0)
            else:
                InterfaceWrapper.getInstance().setHighLowPower(1)

            InterfaceWrapper.getInstance().set_fan_threshold_temperatures(Config.get_instance().fanThreshold["on"],
                                                                          Config.get_instance().fanThreshold["off"])

        def __init__(self):
            super().__init__()
            # Initialize the themes, we need to call this after super.__init__ of the app
            initThemes(self)

            # before calling any other interface methods, first check controller version:
            try:
                Data.getInstance()
            except ControllerVersionException as e:
                useMenuTheme()
                localUpdateScreen = LocalUpdateScreen(e.actualVersion, e.minVersion, self, self)
                localUpdateScreen.focus()
                return

            restart_necessity = migrate()
            if restart_necessity == RestartNecessity.RASPI:
                useMenuTheme()
                restart_screen = RestartScreen(RestartMessage.SYSTEM_CONFIG_APPLIED, self)
                restart_screen.focus()
                return
            elif restart_necessity == RestartNecessity.GUI_WITH_STARTER:
                try:
                    log("Restarting GUI (with starter)...")
                    # stop interface process
                    InterfaceWrapper.getInstance().close()
                    os.execl(DESKTOP_START_SCRIPT_PATH, DESKTOP_START_SCRIPT_PATH)
                except Exception as e:
                    log_exc("Failed to restart GUI", e)
                    sys.exit(1)
            elif restart_necessity == RestartNecessity.GUI_ONLY:
                try:
                    log("Restarting GUI...")
                    # stop interface process
                    InterfaceWrapper.getInstance().close()
                    os.execv(sys.executable, ['python3'] + sys.argv)
                except Exception as e:
                    log_exc("Failed to restart GUI", e)
                    sys.exit(1)

            self.init_controller()

            CanConnectorFactory.get_can_connector_instance().initialize_power_supply()
            CanConnectorFactory.get_can_connector_instance().start_receiving()

            self.title(Data.getInstance().company)
            useDarkTheme()

            # get cursor managed
            CursorSetting.get_instance().manage_cursor_for(self)
            SleepTimer.get_instance().observe(self)

            # Make the window fullscreen and not resizable
            self.attributes("-fullscreen", True)
            self.resizable(FALSE, FALSE)
            self.geometry(f"{DIMENSIONS.APP_WIDTH}x{DIMENSIONS.APP_HEIGHT}")
            self.configure(background="#000000")

            self.rowconfigure(0, weight=1)
            self.columnconfigure(0, weight=1)

            self.container = ttk.Frame(self)
            self.container.grid(row=0, column=0, pady=(0, 20), sticky="wnes")

            self.fetchAndPushCatFrequencyJob = None
            self.operationalInterfaceRestoreJob = None

            self.tunermode = False

            self.autoTuners = list()
            self.manualTuners = list()
            self.autoTuningTuners = list()
            self.autoTuningFromAutoTuners = list()
            self.noTuner = None

            OperationalInterfaceControl.initOperationalInterface()
            self.fetch_and_push_operational_interface_frequency()
            self.restore_operational_interface_when_fallback()

            self.needleScale = None
            self.barScale = None
            self.statusBar = None
            self.antennas = None
            self.hardwareStats = None
            self.deviceNames = None
            self.activeScale = None
            self.initWidgets()

            # Draw the scale
            self.needleScale.drawScaleAndNeedles()
            self.barScale.drawScaleAndBars()
            ScaleTypeSetting.get_instance().initialize_scale_setter(self.switchToScale, self.barScale, self.needleScale)
            self.tuner = None
            # Wait for fetchData to return to display the first tuner

            Data.getInstance().register_fetch_watcher(self.update_after_fetch)
            Data.getInstance().set_fetch_end(self.update_idletasks)
            Data.getInstance().start_fetching(self)
            log("Version: " + Data.getInstance().vars.version.get())
            self.in_menu_mode = False

            DisplaySetting.get_instance().apply_on_startup(self)

            self.restServerSupport = RestServerSupport(
                lambda op: self.standbyOperate.onStandbyOperateClicked(None, op),
                lambda: self.reset.onResetClicked(),
                lambda: self.antennas.is_antenna_change_allowed(),
                lambda antenna_index: self.antennas.simulate_on_antenna_clicked(antenna_index)
            )
            self.restServerSupport.start_rest_server()

            self.update_idletasks()

        def fetch_and_push_operational_interface_frequency(self):
            if not Data.getInstance().PTT:
                OperationalInterfaceControl.operationalInterface.get_and_push_frequency()
            self.fetchAndPushCatFrequencyJob = self.after(20, self.fetch_and_push_operational_interface_frequency)

        def restore_operational_interface_when_fallback(self):
            if OperationalInterfaceControl.operationalInterface.is_fallback():
                OperationalInterfaceControl.operationalInterface.try_restore()
            self.operationalInterfaceRestoreJob = self.after(100, self.restore_operational_interface_when_fallback)

        def initWidgets(self):
            self.container.configure(style="Dashboard.TFrame")
            self.container.columnconfigure(0, weight=54, uniform="dashboard")
            self.container.columnconfigure(1, weight=46, uniform="dashboard")
            self.container.rowconfigure(0, weight=1)
            self.initLeftContainer()
            self.initRightContainer()
            self.initBottomContainer()
            self.update_idletasks()

        def initBottomContainer(self):
            bottom_container = ttk.Frame(self.container, style="Dashboard.TFrame", height=50)
            bottom_container.grid(row=1, column=0, columnspan=2, sticky="nsew")
            bottom_container.grid_propagate(False)
            bottom_container.rowconfigure(0, weight=1)
            bottom_container.columnconfigure(1, weight=1)
            self.deviceNames = DeviceName(bottom_container)
            self.deviceNames.grid(row=0, column=0, sticky="w")
            ttk.Label(bottom_container, textvariable=Config.get_instance().customDeviceNameVar,
                      style="Callsign.TLabel").grid(row=0, column=1)
            self.versionAndCopyright = VersionAndCopyright(bottom_container)
            self.versionAndCopyright.grid(row=0, column=2, sticky="e")
            self.shutdownButton = themes.shutdown_button(bottom_container, self.shutdownPi)
            self.shutdownButton.grid(row=0, column=4, padx=(4, 8), pady=2, sticky="nsew")
            self.menuButton = themes.menu_button(bottom_container, self.onMenuClicked)
            self.menuButton.grid(row=0, column=3, padx=(4, 2), pady=2, sticky="nsew")

        def shutdownPi(self):
            import subprocess
            subprocess.Popen(["sudo", "shutdown", "-h", "now"])

        def initLeftContainer(self):
            left = ttk.Frame(self.container, style="Dashboard.TFrame", width=540, height=520)
            left.grid_propagate(False)
            left.grid(row=0, column=0, padx=(7, 3), pady=(7, 2), sticky="nsew")
            left.columnconfigure(0, weight=1)
            left.rowconfigure(0, weight=8)
            left.rowconfigure(1, weight=1, minsize=68)
            left.rowconfigure(2, weight=1, minsize=68)
            meter = DashboardPanel(left, fill="#0c1319")
            meter.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
            meter.rowconfigure(0, weight=1)
            meter.columnconfigure(0, weight=1)
            self.needleScale = NeedleScale(meter, ScaleTypeSetting.get_instance().change_display_type)
            self.needleScale.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
            self.barScale = BarScale(meter, ScaleTypeSetting.get_instance().change_display_type)
            self.barScale.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
            antenna_panel = DashboardPanel(left)
            antenna_panel.grid(row=1, column=0, pady=(0, 5), sticky="nsew")
            antenna_panel.rowconfigure(0, weight=1)
            antenna_panel.columnconfigure(0, weight=1)
            self.antennas = Antennas(antenna_panel)
            self.antennas.grid(row=0, column=0, padx=4, pady=5, sticky="nsew")
            telemetry_panel = DashboardPanel(left)
            telemetry_panel.grid(row=2, column=0, sticky="nsew")
            telemetry_panel.rowconfigure(0, weight=1)
            telemetry_panel.columnconfigure(0, weight=1)
            self.hardwareStats = HardwareStatistics(telemetry_panel)
            self.hardwareStats.grid(row=0, column=0, padx=3, pady=5, sticky="nsew")

        def initRightContainer(self):
            right = ttk.Frame(self.container, style="Dashboard.TFrame", width=460, height=520)
            right.grid_propagate(False)
            right.grid(row=0, column=1, padx=(3, 7), pady=(7, 2), sticky="nsew")
            right.columnconfigure(0, weight=1)
            right.rowconfigure(0, weight=2)
            right.rowconfigure(1, weight=1)
            tuner_panel = DashboardPanel(right)
            tuner_panel.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
            tuner_panel.columnconfigure(0, weight=1)
            tuner_panel.rowconfigure(1, weight=1)
            self.initInterface(tuner_panel)
            self.initTuners(tuner_panel)
            amplifier_panel = DashboardPanel(right, fill="#0c1319")
            amplifier_panel.grid(row=1, column=0, sticky="nsew")
            amplifier_panel.columnconfigure(0, weight=0)
            amplifier_panel.columnconfigure(1, weight=1)
            amplifier_panel.rowconfigure(1, weight=1)
            ttk.Label(amplifier_panel, text="Amplifier", style="DashboardTitle.TLabel").grid(
                row=0, column=0, padx=13, pady=(8, 0), sticky="w")
            self.statusBar = StatusBar(amplifier_panel, amplifier=True)
            self.statusBar.grid(row=0, column=1, padx=8, pady=(8, 0), sticky="e")
            self.reset = ResetButton(amplifier_panel)
            self.reset.grid(row=0, column=2, padx=(0, 10), pady=(8, 0))
            self.standbyOperate = OperateStandbyButton(amplifier_panel, show_current_mode=True)
            self.standbyOperate.grid(row=1, column=0, columnspan=3, padx=10, pady=(3, 8), sticky="nsew")

        def initInterface(self, tuner_panel):
            header = ttk.Frame(tuner_panel, style="TunerSurface.TFrame")
            header.grid(row=0, column=0, padx=12, pady=(7, 0), sticky="ew")
            header.columnconfigure(1, weight=1)
            ttk.Label(header, text="Tuner", style="DashboardTitle.TLabel").grid(row=0, column=0)
            self.tunerMode = ttk.Label(header, anchor="center")
            self.tunerMode.grid(row=0, column=3, padx=6)
            self.tunerMode.bind("<ButtonRelease-1>", lambda event: self.tuner.onModeClicked(event)
                                if isinstance(self.tuner, Tuner) else None)
            interface_button = ttk.Button(
                header, textvariable=OperationalInterfaceControl.operationalInterface.currentOperationalInterfaceDisplayName,
                style="ActiveDashboardButton.TButton", width=5, command=self.onInterfaceClicked)
            interface_button.grid(row=0, column=4, padx=8)
            self.ptt = ttk.Label(header, text="PTT", style="DashboardStatus.TLabel")
            self.ptt.grid(row=0, column=1, padx=4)
            self.bias = ttk.Label(header, text="BIAS", style="DashboardStatus.TLabel")
            self.bias.grid(row=0, column=2, padx=4)

        def initTuners(self, container):
            # Auto Tuners
            self.autoTuners.append(Tuner(self, container, Tuner.TunerType.AUTO, Tuner.TunerSubType.CL))
            self.autoTuners.append(Tuner(self, container, Tuner.TunerType.AUTO, Tuner.TunerSubType.LC))
            self.autoTuners.append(Tuner(self, container, Tuner.TunerType.AUTO, Tuner.TunerSubType.BYPASS))
            for tuner in self.autoTuners:
                tuner.grid(row=1, column=0, padx=6, pady=5, sticky="nswe")
            # Manual Tuners
            self.manualTuners.append(ManualTuner(self, container, Tuner.TunerSubType.CL))
            self.manualTuners.append(ManualTuner(self, container, Tuner.TunerSubType.LC))
            self.manualTuners.append(ManualTuner(self, container, Tuner.TunerSubType.BYPASS))
            for tuner in self.manualTuners:
                tuner.grid(row=1, column=0, padx=6, pady=5, sticky="nswe")
            # Auto Tuning Tuners
            self.autoTuningTuners.append(Tuner(self, container, Tuner.TunerType.AUTO_TUNING, Tuner.TunerSubType.CL))
            self.autoTuningTuners.append(Tuner(self, container, Tuner.TunerType.AUTO_TUNING, Tuner.TunerSubType.LC))
            self.autoTuningTuners.append(Tuner(self, container, Tuner.TunerType.AUTO_TUNING, Tuner.TunerSubType.BYPASS))
            for tuner in self.autoTuningTuners:
                tuner.grid(row=1, column=0, padx=6, pady=5, sticky="nswe")
            # Auto Tuning Tuners
            self.autoTuningFromAutoTuners.append(
                Tuner(self, container, Tuner.TunerType.AUTOTUNE_FROM_AUTO, Tuner.TunerSubType.CL))
            self.autoTuningFromAutoTuners.append(
                Tuner(self, container, Tuner.TunerType.AUTOTUNE_FROM_AUTO, Tuner.TunerSubType.LC))
            self.autoTuningFromAutoTuners.append(
                Tuner(self, container, Tuner.TunerType.AUTOTUNE_FROM_AUTO, Tuner.TunerSubType.BYPASS))
            for tuner in self.autoTuningFromAutoTuners:
                tuner.grid(row=1, column=0, padx=6, pady=5, sticky="nswe")
            # No Tuner
            self.noTuner = NoTuner(container)
            self.noTuner.grid(row=1, column=0, padx=6, pady=5, sticky="nswe")

        def getTunerFor(self, state, tunerSubType, bypass):
            if state == Data.TunerState.OFF:
                return self.noTuner
            elif state == Data.TunerState.MANUAL:
                tuners = self.manualTuners
            elif state == Data.TunerState.AUTO_TUNING:
                tuners = self.autoTuningTuners
            elif state == Data.TunerState.AUTO_TUNING_FROM_AUTO:
                tuners = self.autoTuningFromAutoTuners
            else:
                tuners = self.autoTuners
            for tuner in tuners:
                if bypass or state == Data.TunerState.BYPASS:
                    if tuner.tunerSubType == Tuner.TunerSubType.BYPASS:
                        return tuner
                elif tunerSubType == tuner.tunerSubType:
                    return tuner
            return None

        def switchToScale(self, scale: Scale):
            scale.lift()
            self.activeScale = scale

        def onInterfaceClicked(self, event=None):
            OperationalInterfaceControl.operationalInterface.switch_operational_interface()

        def onKClicked(self, tuner):
            if Data.getInstance().tunerState != Data.TunerState.MANUAL:
                return
            if tuner.tunerType != Tuner.TunerType.MANUAL or \
                    (tuner.tunerSubType != Tuner.TunerSubType.CL and
                     tuner.tunerSubType != Tuner.TunerSubType.LC):
                return

            InterfaceWrapper.getInstance().set_K(
                Tuner.TunerSubType.CL.value if tuner.tunerSubType != Tuner.TunerSubType.CL else Tuner.TunerSubType.LC.value)
            # We determine the newly shown tuner based on the tuner state, K and bypass returned by the interface

        def onTunerModeClicked(self, tuner):
            if Data.getInstance().tunerState == Data.TunerState.AUTO_TUNING:
                return
            InterfaceWrapper.getInstance().set_tuner_auto(tuner.tunerType == Tuner.TunerType.MANUAL)
            # We determine the newly shown tuner based on the tuner state, K and bypass returned by the interface

        def onBypassClicked(self, tuner):
            if Data.getInstance().tunerState == Data.TunerState.AUTO_TUNING:
                return
            InterfaceWrapper.getInstance().set_tuner_bypass(0 if tuner.tunerSubType == Tuner.TunerSubType.BYPASS else 1)
            # We determine the newly shown tuner based on the tuner state, K and bypass returned by the interface

        # currently not called when running as the handler which is calling this method is not bound to any button
        def onTuneClicked(self):
            self.tunermode = not self.tunermode
            InterfaceWrapper.getInstance().set_tunermode(self.tunermode)
            for tuner in self.manualTuners:
                tuner.updateForTunermode(self.tunermode)

        def onMenuClicked(self):
            if not self.in_menu_mode:
                self.in_menu_mode = True
                self.restServerSupport.stop_rest_server()
                Data.getInstance().stop_fetching()  # TODO also cancel cat frequency?
                menu = Menu(self, self)
                useMenuTheme()
                menu.focus()

        def onMenuClose(self):
            useDarkTheme()
            Data.getInstance().start_fetching(self)
            self.restServerSupport.start_rest_server()
            self.in_menu_mode = False

        def onUpdateClicked(self, updateDelegate, filepath=None, startup=False):
            self.updateDelegate = updateDelegate
            if not startup:
                Data.getInstance().stop_fetching()
                self.cancelFetchAndPushCatFrequency()  # TODO ensure univ mode?
                CanConnectorFactory.get_can_connector_instance().stop_receiving()
            updateInProgress = UpdateInProgress(self, self, filepath)
            useMenuTheme()
            updateInProgress.focus()

        def onUpdateFailed(self):
            self.updateDelegate.onUpdateFailed()

        def onUpdateFinished(self):
            self.updateDelegate.onUpdateFinished()
            # Normally the handling of `this` would be before the updateDelegate handling

            # Show the restart screen
            restartScreen = RestartScreen(RestartMessage.UPDATED, self)
            restartScreen.focus()

        def updateTunerForFetchData(self):
            newTuner = self.getTunerFor(Data.getInstance().tunerState, Tuner.TunerSubType(Data.getInstance().K),
                                        Data.getInstance().bypass)
            if newTuner != self.tuner:
                self.tuner = newTuner
                if isinstance(newTuner, Tuner):
                    self.tunerMode.configure(text=newTuner.get_mode_string(), style=newTuner.get_mode_button_style())
                    self.tunerMode.grid()
                else:
                    self.tunerMode.grid_remove()
                newTuner.show()
            newTuner.update_after_fetch_data()

        def update_after_fetch(self):
            self.activeScale.update_scale()
            self.updateTunerForFetchData()
            self.antennas.update_antenna_buttons()  # fetchData is called also on menu close
            self.ptt.configure(style="Active.DashboardStatus.TLabel" if Data.getInstance().PTT
                               else "DashboardStatus.TLabel")
            self.bias.configure(style="Active.DashboardStatus.TLabel" if Data.getInstance().BIAS
                                else "DashboardStatus.TLabel")

        def cancelFetchAndPushCatFrequency(self):
            if self.fetchAndPushCatFrequencyJob is None:
                return
            self.after_cancel(self.fetchAndPushCatFrequencyJob)
            self.fetchAndPushCatFrequencyJob = None

        def onCloseApplication(self):
            self.destroy()
            # window has to be removed from cursor management to prevent errors on next cursor change
            CursorSetting.get_instance().stop_managing_cursor_for(self)
            SleepTimer.get_instance().stop_observing(self)

        def report_callback_exception(self, exctype, excvalue, tb):
            sys.last_type = exctype
            sys.last_value = excvalue
            sys.last_traceback = tb
            log_exc("Exception in Tkinter callback", excvalue, exctype, tb)


    log("============ APPLICATION STARTUP =============")
    if preview_mode:
        from desktop_preview import run_preview
        run_preview(App)
    else:
        app = App()
        app.mainloop()
        InterfaceWrapper.getInstance().close()
