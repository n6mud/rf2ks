from functools import lru_cache
from abc import ABC, abstractmethod
from enum import Enum
from tkinter import ttk, Canvas

from PIL import ImageTk, Image

from interface import InterfaceWrapper
from data import Data
from config import Config
from dimensions import DIMENSIONS
#from themes import logo


class TunerFrame(ttk.Frame, ABC):

    def __init__(self, container):
        super().__init__(container, style="TunerSurface.TFrame")

    def grid(self, cnf={}, **kw):
        super().grid(cnf, **kw)
        # Let Tk finish constructing the layout before drawing the schematic.
        self.after_idle(self.after_grid_action)

    @abstractmethod
    def after_grid_action(self):
        pass

    def show(self):
        self.lift()

    def update_after_fetch_data(self):
        pass


logo = None


class NoTuner(TunerFrame):

    def __init__(self, container):
        super().__init__(container)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        global logo
        logo = ImageTk.PhotoImage(Image.open(Data.getInstance().company.getLogo()))
        ttk.Label(self, image=logo).grid(row=0, column=0)

    def after_grid_action(self):
        pass


class Tuner(TunerFrame):

    class TunerType(Enum):

        AUTO = 0
        MANUAL = 1
        AUTO_TUNING = 2,
        AUTOTUNE_FROM_AUTO = 3

    class TunerSubType(Enum):

        CL = 0
        LC = 1
        BYPASS = 2

        def get_image_path(self):
            if self.value == 0:
                return "resources/CL.png"
            if self.value == 1:
                return "resources/LC.png"
            if self.value == 2:
                return "resources/Bypass.png"

    def __init__(self, delegate, container, tunerType, tunerSubType):
        if tunerType == Tuner.TunerType.MANUAL:
            if type(self) != ManualTuner:
                raise Exception("Type Manual only allowed for ManualTuner")
        super().__init__(container)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=1)

        self.delegate = delegate
        self.tunerType = tunerType
        self.tunerSubType = tunerSubType
        self.notTunedLabel = None
        self.atuBypassed = None
        self.inductance = None
        self.capacity = None

        self.flashStoreJob = None

        self.canvas = None
        self.tunerImage = None
        self.tunerImageOnCanvas = None

        self.modeButton = None
        self.adjustmentLabel = None
        self.frequencyTLabel = None
        self.bypassButton = None
        self.reset_tuner_button = None
        self.storeButton = None

        self.header = None
        self.create_header()
        self.create_canvas()
        self.create_footer()

    def get_mode_string(self):
        if self.tunerType == Tuner.TunerType.AUTO or self.tunerType == Tuner.TunerType.AUTOTUNE_FROM_AUTO:
            return "AUTO"
        else:
            return "MAN"

    def get_mode_button_style(self):
        if self.tunerType == Tuner.TunerType.AUTO or self.tunerType == Tuner.TunerType.AUTOTUNE_FROM_AUTO:
            return "Auto.Mode.Header.Tuner.TLabel"
        else:
            return "Manual.Mode.Header.Tuner.TLabel"

    def create_header(self):
        self.header = ttk.Frame(self, style="TunerSurface.TFrame")
        self.header.columnconfigure(0, weight=1)
        self.header.columnconfigure(1, weight=1)
        self.header.grid(row=0, column=0, columnspan=3, sticky="ew")
        self.frequencyTLabel = ttk.Label(self.header, anchor="center",
                                         style="DashboardFrequency.TLabel")
        self.frequencyTLabel.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.adjustmentLabel = ttk.Label(self.header, anchor="center",
                                         style="DashboardDetail.TLabel")
        self.adjustmentLabel.grid(row=3, column=0, columnspan=2, sticky="ew")
        if self.tunerType != Tuner.TunerType.MANUAL:
            self.adjustmentLabel.configure(textvariable=Data.getInstance().vars.f_t_tuner_text)

        self.segment = ttk.Label(self.header, anchor="center", style="DashboardSegment.TLabel")
        self.segment.grid(row=2, column=0, columnspan=2, sticky="ew")

    def create_canvas(self):
        self.canvas = Canvas(self, borderwidth=0, highlightthickness=0,
                             bg="#0c1319", height=48)
        self.rowconfigure(1, weight=1)
        self.canvas.grid(row=1, column=0, columnspan=3, padx=24, pady=(3, 2), sticky="nsew")

    def create_footer(self):
        container = ttk.Frame(self, style="TunerSurface.TFrame")
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)
        container.columnconfigure(2, weight=1)
        container.grid(row=2, column=0, columnspan=3, sticky="ew")
        self.bypassButton = ttk.Label(container, text="Bypass", anchor="center",
                                      style="SecondaryDashboardButton.TLabel")
        self.bypassButton.bind("<ButtonRelease-1>", self.onBypassClicked, True)
        self.bypassButton.grid(row=1, column=0, padx=2, sticky="ew")
        self.reset_tuner_button = ttk.Label(container, text="Reset Tuner", anchor="center",
                                            style="SecondaryDashboardButton.TLabel")
        self.reset_tuner_button.bind("<ButtonRelease-1>", self.onResetTunerClicked, True)
        self.reset_tuner_button.grid(row=1, column=1, padx=2, sticky="ew")
        self.storeButton = ttk.Label(container, text="Store", anchor="center",
                                     style="SecondaryDashboardButton.TLabel")
        self.storeButton.bind("<ButtonRelease-1>", self.onStoreClicked, True)
        self.storeButton.grid(row=1, column=2, padx=2, sticky="ew")
        self.tuneButton = ttk.Label(container, text="Tune & Store", anchor="center",
                                    style="PrimaryDashboardButton.TLabel", padding=(5, 20))
        self.tuneButton.bind("<ButtonRelease-1>", self.onTuneClicked, True)
        self.tuneButton.grid(row=0, column=0, columnspan=3, padx=2, pady=(4, 7), sticky="nsew")
        self.after_idle(lambda: container.rowconfigure(
            0, minsize=2 * self.tuneButton.winfo_reqheight() + 11))
        self.drawTuner()
        self.diagramWindowPositions = {
            item: self.canvas.coords(item)
            for item in self.canvas.find_all()
            if self.canvas.type(item) == "window"
        }
        self.update_footer()

    def can_tune(self):
        data = Data.getInstance()
        minimum = 0 if Config.get_instance().transceiverCanSetPowerForAutotuneVar.get() else 3
        return (data.tunerState in (Data.TunerState.AUTO, Data.TunerState.MANUAL)
                and not data.inOperate and minimum <= data.P_F <= 30)

    def onTuneClicked(self, _):
        if not self.can_tune():
            return
        InterfaceWrapper.getInstance().autotune()
        Data.getInstance().fetch_data_once()

    def create_tuner_image(self):
        diagram_height = max(1, self.canvas.winfo_height())
        for item, (x, y) in self.diagramWindowPositions.items():
            self.canvas.coords(item, x, min(diagram_height - 12, y * diagram_height / 94))
        self.tunerImage = ImageTk.PhotoImage(self.colored_schematic(self.tunerSubType).resize((self.canvas.winfo_width(),
                                                self.canvas.winfo_height()), Image.ANTIALIAS))
        if self.tunerImageOnCanvas is None:
            self.tunerImageOnCanvas = self.canvas.create_image(0, 0, image=self.tunerImage, anchor="nw")
        else:
            self.canvas.itemconfig(self.tunerImageOnCanvas, image=self.tunerImage)

    @staticmethod
    @lru_cache(maxsize=3)
    def colored_schematic(subtype):
        source = Image.open(subtype.get_image_path()).convert("RGBA")
        pixels = source.load()
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, alpha = pixels[x, y]
                if max(r, g, b) > 40:
                    color = (53, 189, 243) if x < 45 or x > source.width - 45 else (101, 189, 207)
                    pixels[x, y] = (*color, alpha)
                else:
                    pixels[x, y] = (0, 0, 0, 0)
        return source

    def getLMiddlePoint(self):
        if self.tunerType == Tuner.TunerType.AUTO:
            return 195, 37
        return (247, 42) if self.tunerSubType == Tuner.TunerSubType.CL else (144, 42)

    def getLAnchor(self):
        return "center"

    def getCMiddlePoint(self):
        if self.tunerType == Tuner.TunerType.AUTO:
            return (127, 65) if self.tunerSubType == Tuner.TunerSubType.CL else (265, 65)
        return (247, 74) if self.tunerSubType == Tuner.TunerSubType.CL else (144, 74)

    def getCAnchor(self):
        if self.tunerType == Tuner.TunerType.AUTO:
            return "nw" if self.tunerSubType == Tuner.TunerSubType.CL else "ne"
        return "center"

    decrementIncrementWidth = 40

    def getTextForValueAdjustButton(self, isIncrement, isSubtleAdjustment):
        character = "+" if isIncrement else "-"
        return character + ("1" if isSubtleAdjustment else "10")

    def after_grid_action(self):
        self.canvas.bind("<Configure>", lambda _: self.create_tuner_image())
        self.create_tuner_image()

    def drawTuner(self):
        self.notTunedLabel = ttk.Label(self, text="Not Tuned", style="NotTuned.Tuner.TLabel")
        self.canvas.create_window((200, 66), anchor="center", window=self.notTunedLabel)

        if self.tunerSubType == Tuner.TunerSubType.BYPASS:
            if self.tunerType == Tuner.TunerType.AUTO:
                self.atuBypassed = ttk.Label(self, text="ATU bypassed")
                self.canvas.create_window((200, 66), anchor="center", window=self.atuBypassed)
        else:
            self.inductance = ttk.Label(self, textvariable=Data.getInstance().vars.L, style="SchematicValue.TLabel")
            self.canvas.create_window(self.getLMiddlePoint(), anchor=self.getLAnchor(), window=self.inductance)
            self.capacity = ttk.Label(self, textvariable=Data.getInstance().vars.C, style="SchematicValue.TLabel")
            self.canvas.create_window(self.getCMiddlePoint(), anchor=self.getCAnchor(), window=self.capacity)

    def update_after_fetch_data(self):
        self.update_footer()
        if Data.getInstance().errorState == Data.ErrorState.NOT_TUNED:
            self.update_for_not_tuned()
        else:
            self.update_for_tuned()

    def update_footer(self):
        data = Data.getInstance()
        self.bypassButton.configure(style=("ActiveDashboardButton.TLabel" if data.bypass
                                           else "SecondaryDashboardButton.TLabel"))
        self.bypassButton.state(["disabled"] if self.is_bypass_disabled() else ["!disabled"])
        self.reset_tuner_button.state(
            ["disabled"] if self.is_reset_tuner_disabled() else ["!disabled"])
        self.storeButton.state(["disabled"] if self.is_store_disabled() else ["!disabled"])
        tuning = data.tunerState in (Data.TunerState.AUTO_TUNING, Data.TunerState.AUTO_TUNING_FROM_AUTO)
        self.tuneButton.configure(text="Tuning..." if tuning else
                                  ("Tune & Store" if data.tunerState == Data.TunerState.AUTO else "Tune"))
        self.tuneButton.state(["!disabled"] if self.can_tune() else ["disabled"])
        self.segment.configure(text=f"{data.segmentSize} kHz segment")
        self.frequencyTLabel.configure(text=f"{data.f_t / 1000000:.3f} MHz")

    def update_for_not_tuned(self):
        self.notTunedLabel.lift()
        self.adjustmentLabel.configure(style="Invisible.Header.Tuner.TLabel")
        self.frequencyTLabel.configure(style="DashboardFrequency.TLabel")
        if self.inductance:
            self.inductance.lower(self.canvas)
        if self.capacity:
            self.capacity.lower(self.canvas)
        if self.atuBypassed:
            self.atuBypassed.lower(self.canvas)

    def update_for_tuned(self):
        self.notTunedLabel.lower(self.canvas)
        if Data.getInstance().adjustment == 1:
            self.adjustmentLabel.configure(style="DashboardDetail.TLabel")
            self.frequencyTLabel.configure(style="DashboardFrequency.TLabel")
        else:
            self.adjustmentLabel.configure(style="NeighborSegment.Header.Tuner.TLabel")
            self.frequencyTLabel.configure(style="DashboardFrequency.TLabel")
        if self.inductance:
            self.inductance.lift()
        if self.capacity:
            self.capacity.lift()
        if self.atuBypassed:
            self.atuBypassed.lift()

    def onModeClicked(self, _):
        if Data.getInstance().inOperate and Data.getInstance().PTT:
            return
        self.delegate.onTunerModeClicked(self)

    def onBypassClicked(self, _):
        if self.is_bypass_disabled():
            return
        self.delegate.onBypassClicked(self)

    def is_bypass_disabled(self):
        return Data.getInstance().inOperate

    def onResetTunerClicked(self, _):
        if self.is_reset_tuner_disabled():
            return
        InterfaceWrapper.getInstance().reset_tuner()

    def is_reset_tuner_disabled(self):
        return Data.getInstance().tunerState != Data.TunerState.MANUAL or Data.getInstance().inOperate

    def onStoreClicked(self, _):
        if self.is_store_disabled():
            return
        InterfaceWrapper.getInstance().store_tuner()
        self.flashStoreButton()

    def is_store_disabled(self):
        return Data.getInstance().tunerState != Data.TunerState.MANUAL or Data.getInstance().inOperate

    def flashStoreButton(self, count=5):
        if self.flashStoreJob is not None:
            self.after_cancel(self.flashStoreJob)
            self.flashStoreJob = None
        newStyle = ("Big.Button.Tuner.TLabel" if (count % 2 == 0) else "Highlight.Big.Button.Tuner.TLabel")
        self.storeButton.configure(style=newStyle)
        if count > 0:
            count -= 1
            self.flashStoreJob = self.after(100, lambda: self.flashStoreButton(count))


class ManualTuner(Tuner):

    def __init__(self, delegate, container,  tunerSubType):
        self.manualTunerAdjustButtons = list()
        self.kButton = None
        super().__init__(delegate, container, Tuner.TunerType.MANUAL, tunerSubType)


    def create_header(self):
        super().create_header()
        if self.tunerSubType != Tuner.TunerSubType.BYPASS:
            self.kButton = ttk.Button(self.header, text="K", style="K.Header.Tuner.TButton", command=self.onKClicked)
            self.kButton.grid(row=0, column=0, sticky="w")

    def drawTuner(self):
        super().drawTuner()
        if self.tunerSubType != Tuner.TunerSubType.BYPASS:
            # Decrease Inductance
            self.create_value_adjust_button(True, False, False)
            self.create_value_adjust_button(True, False, True)
            # Increase Inductance
            self.create_value_adjust_button(True, True, False)
            self.create_value_adjust_button(True, True, True)
            # Decrease Capacity
            self.create_value_adjust_button(False, False, False)
            self.create_value_adjust_button(False, False, True)
            # Increase Capacity
            self.create_value_adjust_button(False, True, False)
            self.create_value_adjust_button(False, True, True)

    def create_value_adjust_button(self, forInductance, isIncrement, isSubtleAdjustment):
        factor = 1 if isSubtleAdjustment else 10
        if isIncrement:
            if forInductance:
                change_value = lambda fixed_factor=factor: on_increment_l(fixed_factor)
            else:
                change_value = lambda fixed_factor=factor: on_increment_c(fixed_factor)
        else:
            if forInductance:
                change_value = lambda fixed_factor=factor: on_decrement_l(fixed_factor)
            else:
                change_value = lambda fixed_factor=factor: on_decrement_c(fixed_factor)
        button = ttk.Button(self, text=self.getTextForValueAdjustButton(isIncrement, isSubtleAdjustment), width=3, padding=(2, 5),
                            command=change_value, style="Adjust.Tuner.TButton")

        coordinates = self.getLMiddlePoint() if forInductance else self.getCMiddlePoint()
        coordinateAdjustment = 71 if isSubtleAdjustment else 121
        coordinates = (coordinates[0] + (coordinateAdjustment if isIncrement else -coordinateAdjustment), coordinates[1])
        self.manualTunerAdjustButtons.append(button)
        self.canvas.create_window(coordinates, window=button)

    def update_after_fetch_data(self):
        super().update_after_fetch_data()
        if is_manual_tuning_allowed():
            new_state = '!disabled'
        else:
            new_state = 'disabled'
        for button in self.manualTunerAdjustButtons:
            button.configure(state=new_state)
        if self.kButton is not None:
            self.kButton.configure(state=new_state)

    def update_for_not_tuned(self):
        super().update_for_not_tuned()
        for button in self.manualTunerAdjustButtons:
            button.lower(self.canvas)

    def update_for_tuned(self):
        super().update_for_tuned()
        for button in self.manualTunerAdjustButtons:
            button.lift()

    def onKClicked(self):
        if is_manual_tuning_allowed():
            self.delegate.onKClicked(self)


def on_decrement_l(factor):
    if is_manual_tuning_allowed():
        InterfaceWrapper.getInstance().decrement_L(factor)


def on_increment_l(factor):
    if is_manual_tuning_allowed():
        InterfaceWrapper.getInstance().increment_L(factor)


def on_decrement_c(factor):
    if is_manual_tuning_allowed():
        InterfaceWrapper.getInstance().decrement_C(factor)


def on_increment_c(factor):
    if is_manual_tuning_allowed():
        InterfaceWrapper.getInstance().increment_C(factor)


def is_manual_tuning_allowed():
    if Data.getInstance().tunerState != Data.TunerState.MANUAL:
        return False
    if Data.getInstance().inOperate and Data.getInstance().PTT:
        return False
    if Data.getInstance().P_F > 30:
        return False
    return True
