from abc import ABC, abstractmethod
from math import cos, pi, sin, log
from pathlib import Path
from tkinter import ttk, Canvas

from PIL import ImageTk, Image

from config import Config
from data import Data
from dimensions import DIMENSIONS


class Scale(ABC, ttk.Frame):

    def __init__(self, container, scale_click_callback=None):
        super().__init__(container, height=DIMENSIONS.SCALE_HEIGHT)
        self.grid_propagate(False)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.canvas = Canvas(self, borderwidth=0, highlightthickness=0, bg="#000000")
        self.canvas.grid(sticky="wnes")
        if scale_click_callback is not None:
            self.canvas.bind('<ButtonRelease-1>', lambda _: scale_click_callback())

    @abstractmethod
    def update_scale(self):
        pass


class NeedleScale(Scale):
    circleRadius = 390
    coveredDegrees = 60  # The Scale covers 60ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â° of the full circle
    forwardStartPoint = (429, 428)
    reflectedStartPoint = (129, 431)
    scaleFactors = [10, 1, 100]  # 0: Standby, 1: Operate, 2: Tune

    def __init__(self, container, scale_click_callback):
        super().__init__(container, scale_click_callback)
        self.images = None
        self.activeScaleIndex = 0
        self.curImage = None
        self.activeScaleFactor = self.scaleFactors[self.activeScaleIndex]
        self.backgroundImage = None

        self.fpercentage = 0
        self.rpercentage = 0

    def drawScaleAndNeedles(self):
        # Call update_idletasks to make all geometry changes active so that winfo_width/height return correct values
        self.update_idletasks()

        images = [Image.open("resources/kreuzzeiger_standby.png"), Image.open("resources/kreuzzeiger_operate.png"),
                  Image.open("resources/kreuzzeiger_tuner.png")]
        self.images = [
            ImageTk.PhotoImage(image.resize((self.canvas.winfo_width(), self.canvas.winfo_height()), Image.ANTIALIAS))
            for image in images]
        self.curImage = self.images[self.activeScaleIndex]
        self.backgroundImage = self.canvas.create_image(0, 0, image=self.curImage, anchor="nw")

        self.drawNeedles()

    def calculateForwardCoordinates(self, percentage):
        if percentage < 0:
            percentage = 0
        elif percentage > 1:
            percentage = 1
        nullPointAngle = 20.2
        x = 429 - (self.circleRadius * cos(2 * pi * ((nullPointAngle + self.coveredDegrees * percentage) / 360)))
        y = 428 - (self.circleRadius * sin(2 * pi * ((nullPointAngle + self.coveredDegrees * percentage) / 360)))
        return x, y

    def calculateReflectedCoordinates(self, percentage):
        if percentage < 0:
            percentage = 0
        elif percentage > 1:
            percentage = 1
        nullPointAngle = 21.3
        x = 129 + (self.circleRadius * cos(2 * pi * ((nullPointAngle + self.coveredDegrees * percentage) / 360)))
        y = 431 - (self.circleRadius * sin(2 * pi * ((nullPointAngle + self.coveredDegrees * percentage) / 360)))
        return x, y

    def drawNeedles(self):
        needleOptions = {"width": 2, "fill": "white"}
        self.forwardNeedle = self.canvas.create_line(*self.forwardStartPoint,
                                                     self.calculateForwardCoordinates(self.fpercentage),
                                                     needleOptions)
        self.reflectNeedle = self.canvas.create_line(*self.reflectedStartPoint,
                                                     self.calculateReflectedCoordinates(self.rpercentage),
                                                     needleOptions)

    def update_scale(self):
        # Switch to the correct scale
        self.switchToScale(
            1 if Data.getInstance().inOperate else 2 if Data.getInstance().tunerState == Data.TunerState.MANUAL and Data.getInstance().P_F <= 30 else 0)
        forward_linear_limit = 200 / self.activeScaleFactor
        backward_linear_limit = 100 / self.activeScaleFactor
        # Update the needles
        if Data.getInstance().P_F < forward_linear_limit:  # linear approximation from zero
            self.fpercentage = self.forward_log(forward_linear_limit) * Data.getInstance().P_F / forward_linear_limit
        else:
            self.fpercentage = self.forward_log(Data.getInstance().P_F)
        if Data.getInstance().P_R < backward_linear_limit / self.activeScaleFactor:  # linear approximation from zero
            self.rpercentage = self.reflected_log(
                backward_linear_limit) * Data.getInstance().P_R / backward_linear_limit
        else:
            self.rpercentage = self.reflected_log(Data.getInstance().P_R)
        forwardCoordinates = self.calculateForwardCoordinates(self.fpercentage)
        self.canvas.coords(self.forwardNeedle, *self.forwardStartPoint, *forwardCoordinates)
        reflectedCoordinates = self.calculateReflectedCoordinates(self.rpercentage)
        self.canvas.coords(self.reflectNeedle, *self.reflectedStartPoint, *reflectedCoordinates)

    def forward_log(self, f):
        multiplied_f = f * self.activeScaleFactor
        return log(multiplied_f / 1000) * 0.27979 + 0.6933

    def reflected_log(self, r):
        multiplied_r = r * self.activeScaleFactor
        return log(multiplied_r) * 0.33525 - 1.3189

    def switchToScale(self, index):
        if index == self.activeScaleIndex:
            return
        self.activeScaleIndex = index
        self.activeScaleFactor = self.scaleFactors[index]
        self.canvas.itemconfig(self.backgroundImage, image=self.images[self.activeScaleIndex])
        self.update_scale()


class BarScale(Scale):
    def __init__(self, container, scale_click_callback=None, only_forward=False):
        super().__init__(container, scale_click_callback)
        self.onlyForward = only_forward
        self.canvas.configure(background="#0c1319")
        self.forward = None
        image_path = Path(__file__).resolve().parents[1] / "resources" / "audio-outlaws.jpg"
        with Image.open(str(image_path)) as source:
            self.powerBackground = source.convert("RGB")
        self.powerBackgroundImage = None
        self.backgroundSetting = Config.get_instance().audioOutlawsBackground
        self.backgroundTrace = self.backgroundSetting.trace_add(
            "write", lambda *args: self.drawScaleAndBars())
        self.canvas.bind("<Configure>", lambda event: self.drawScaleAndBars())

    def drawScaleAndBars(self):
        width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        if width <= 1 or canvas_height <= 1:
            return
        self.canvas.delete("all")
        if self.backgroundSetting.get():
            artwork = self.powerBackground.resize((width, canvas_height), Image.ANTIALIAS)
            background = Image.blend(
                Image.new("RGB", artwork.size, "#0c1319"), artwork, 0.20)
            self.powerBackgroundImage = ImageTk.PhotoImage(background)
            self.canvas.create_image(0, 0, anchor="nw", image=self.powerBackgroundImage)
        else:
            self.powerBackgroundImage = None
        height = canvas_height / (1 if self.onlyForward else 3)
        label_font = ("Helvetica", -round(height * 0.13), "bold")
        digit_font = ("Helvetica", -round(min(height * 0.62, width * 0.16)), "bold")

        def readout(row, column, label, color):
            x = width * (0.25 + 0.5 * column)
            self.canvas.create_text(x, height * (row + 0.17), text=label,
                                    fill=color, font=label_font)
            return self.canvas.create_text(x, height * (row + 0.60),
                                           fill=color, font=digit_font)

        def pair(row, label, peak_label):
            return (readout(row, 0, label, "#35bdf3"),
                    readout(row, 1, peak_label, "#d7a84a"))

        self.forward = pair(0, "Forward Power (W)", "Peak Power (W)")
        if not self.onlyForward:
            self.reflected = pair(1, "Reflected Power (W)", "Peak Reflected Power (W)")
            self.swr = pair(2, "SWR", "Peak SWR")
        self.update_scale()

    def update_scale(self):
        if self.forward is None:
            return
        data = Data.getInstance()
        self.update_pair(self.forward, data.P_F, data.overall_max_P_F, ",.0f")
        if not self.onlyForward:
            self.update_pair(self.reflected, data.P_R, data.overall_max_P_R, ",.0f")
            self.update_pair(self.swr, data.SWR, data.overall_max_SWR, ".2f")

    def destroy(self):
        self.backgroundSetting.trace_remove("write", self.backgroundTrace)
        super().destroy()

    def update_pair(self, items, current, peak, number_format):
        self.canvas.itemconfigure(items[0], text=format(current, number_format))
        self.canvas.itemconfigure(items[1], text=format(peak, number_format))
