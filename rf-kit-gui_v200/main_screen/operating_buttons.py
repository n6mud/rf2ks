import timeit
from abc import ABC, abstractmethod
from tkinter import Canvas, ttk, StringVar

from PIL import Image, ImageTk

from config import Config
from interface import InterfaceWrapper
from canBus.canConnectorFactory import CanConnectorFactory
from data import Data


class OperatingButton(ttk.Label, ABC):

    def __init__(self, container, text=None, textvariable=None, imageName=None, side=None, **kwargs):
        super().__init__(container, text=text, textvariable=textvariable, compound="top", **kwargs)

        if imageName is not None and side is not None:
            img = Image.open(imageName)
            img = img.resize((side, side), Image.ANTIALIAS)
            self.curImage = ImageTk.PhotoImage(img)
            self.configure(image=self.curImage)
        Data.getInstance().register_fetch_watcher(self.update_after_fetch_data)

    def destroy(self):
        Data.getInstance().unregister_fetch_watcher(self.update_after_fetch_data)
        super().destroy()

    @abstractmethod
    def update_after_fetch_data(self):
        pass


class TuneButton(OperatingButton):
    def __init__(self, container):
        self.label = StringVar(value="Tune")
        super().__init__(container, textvariable=self.label, style="Off.Tunemode.OperatingButton.TLabel")
        self.bind("<ButtonRelease-1>", self.onAutotuneClicked)
        self.isEnabled = True

    def onAutotuneClicked(self, _):
        if not self.isEnabled:
            return
        if Data.getInstance().inOperate and Data.getInstance().PTT:
            return

        InterfaceWrapper.getInstance().autotune()
        Data.getInstance().fetch_data_once()

    def update_after_fetch_data(self):
        if Data.getInstance().tunerState is Data.TunerState.AUTO or Data.getInstance().tunerState is Data.TunerState.AUTO_TUNING_FROM_AUTO:
            self.label.set("Tune & Store")
        else:
            self.label.set("Tune")

        if Data.getInstance().tunerState is Data.TunerState.AUTO_TUNING or Data.getInstance().tunerState is Data.TunerState.AUTO_TUNING_FROM_AUTO:
            self.isEnabled = False
            new_style = "On.Tunemode.OperatingButton.TLabel"
        elif Data.getInstance().tunerState is not Data.TunerState.MANUAL and Data.getInstance().tunerState is not Data.TunerState.AUTO:
            self.isEnabled = False
            new_style = "Disabled.Tunemode.OperatingButton.TLabel"
        elif Data.getInstance().inOperate or Data.getInstance().P_F < self.minimum_tune_power() or Data.getInstance().P_F > 30.:
            self.isEnabled = False
            new_style = "Disabled.Tunemode.OperatingButton.TLabel"
        else:
            self.isEnabled = True
            new_style = "Off.Tunemode.OperatingButton.TLabel"
        self.configure(style=new_style)

    def minimum_tune_power(self):
        if Config.get_instance().transceiverCanSetPowerForAutotuneVar.get():
            return 0.
        else:
            return 3.


class ResetButton(OperatingButton):
    def __init__(self, container, large=False):
        self.onStyle = "ResetActiveDashboardButton.TLabel"
        self.offStyle = "ResetDashboardButton.TLabel"
        super().__init__(container, "Reset", anchor="center", style=self.offStyle)
        self.bind("<ButtonRelease-1>", self.onResetClicked)
        self.flashResetJob = None
        self.isEnabled = True

    def onResetClicked(self, _=None):
        if not self.isEnabled:
            return False
        if Data.getInstance().inOperate and Data.getInstance().PTT:
            return False
        InterfaceWrapper.getInstance().reset_error_state()
        self.after(5000, CanConnectorFactory.get_can_connector_instance().initialize_power_supply)
        self.flashResetButton()
        return True

    def flashResetButton(self, count=5):
        if self.flashResetJob is not None:
            self.after_cancel(self.flashResetJob)
            self.flashResetJob = None
        new_style = (self.offStyle if (count % 2 == 0) else self.onStyle)
        self.configure(style=new_style)
        if count > 0:
            count -= 1
            self.flashResetJob = self.after(300, lambda: self.flashResetButton(count))

    def update_after_fetch_data(self):
        if Data.getInstance().tunerState is not Data.TunerState.AUTO_TUNING:
            self.isEnabled = True
        else:
            self.isEnabled = False

        self.state(["disabled"] if not self.isEnabled or Data.getInstance().PTT else ["!disabled"])
        if Data.getInstance().vars.status.get():  # error message visible
            self.state(['alternate'])
        else:
            self.state(['!alternate'])


class OperateStandbyButton(OperatingButton):
    def __init__(self, container, large=False, show_current_mode=False):
        self.show_current_mode = show_current_mode
        self.operateStyle = "OperateToggle.TLabel"
        self.standbyStyle = "StandbyToggle.TLabel"
        super().__init__(container, "Standby", anchor="center", style=self.standbyStyle)
        self.bind("<ButtonRelease-1>", self.onStandbyOperateClicked)
        self.isEnabled = True

    def onStandbyOperateClicked(self, _=None, to_operate=None):
        if not self.isEnabled:
            return False
        if Data.getInstance().PTT:
            return False
        if Data.getInstance().inOperate:
            if to_operate is None or not to_operate:
                self.onSetToStandby()
        else:
            if to_operate is None or to_operate:
                self.onSetToOperate()
        return True

    def onSetToOperate(self):
        InterfaceWrapper.getInstance().set_operate()

    def onSetToStandby(self):
        InterfaceWrapper.getInstance().set_standby()

    def update_after_fetch_data(self):
        if Data.getInstance().tunerState is not Data.TunerState.AUTO_TUNING:
            self.isEnabled = (Data.getInstance().errorState == Data.ErrorState.NONE)
        else:
            self.isEnabled = False

        self.state(["disabled"] if not self.isEnabled or Data.getInstance().PTT else ["!disabled"])
        if Data.getInstance().inOperate:
            self.configure(style=self.operateStyle, text="Operate" if self.show_current_mode else "Standby")
        else:
            self.configure(style=self.standbyStyle, text="Standby" if self.show_current_mode else "Operate")


class OperatingButtons(ttk.Frame):
    def __init__(self, container, contest=False):
        super().__init__(container, style="AmplifierBody.TFrame")
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)
        indicator = ttk.Frame(self, style="AmplifierBody.TFrame")
        indicator.grid(row=0, column=0, columnspan=2)
        self.statusDot = Canvas(indicator, width=30, height=30, background="#0c1319",
                                highlightthickness=0, borderwidth=0)
        self.dot = self.statusDot.create_oval(2, 2, 28, 28, outline="")
        self.statusDot.pack(side="left", padx=(0, 9))
        self.status = ttk.Label(indicator, anchor="center", style="DashboardMode.TLabel")
        self.status.pack(side="left")
        self.reset = ResetButton(self, contest)
        self.reset.grid(row=1, column=1, padx=(3, 0), sticky="nsew")
        self.standbyOperate = OperateStandbyButton(self, contest)
        self.standbyOperate.grid(row=1, column=0, padx=(0, 3), sticky="nsew")
        Data.getInstance().register_fetch_watcher(self.update_status)
        self.update_status()

    def update_status(self):
        operate = Data.getInstance().inOperate
        self.status.configure(text=("OPERATE" if operate else "STANDBY"),
                              foreground=("#ff5147" if operate else "#35BDF3"))
        self.statusDot.itemconfigure(self.dot, fill=("#ff5147" if operate else "#35BDF3"))

    def destroy(self):
        Data.getInstance().unregister_fetch_watcher(self.update_status)
        super().destroy()
