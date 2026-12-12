from tkinter import ttk
from tkinter import font as tkfont

from PIL import ImageTk, Image, ImageDraw, ImageFont
from pathlib import Path

style = None


def getStyleFontFromTkFont(font):
    return f"{font.cget('family')} {str(font.cget('size'))} {font.cget('weight')}"


def copyFontWithOptions(font, **kwargs):
    copy = font.copy()
    copy.config(**kwargs)
    return copy


radiobuttonEmpty = None
radiobuttonSelected = None

blueRadiobuttonEmpty = None
blueRadiobuttonSelected = None

checkboxEmpty = None
checkboxSelected = None

trashIcon = None

upIcon = None
topIcon = None
downIcon = None
bottomIcon = None

standbyImg = None
operateImg = None
largeStandbyImg = None
largeOperateImg = None

tunemodeDisabledImg = None
tunemodeOffImg = None
tunemodeOnImg = None

resetOnImg = None
resetOffImg = None
resetErrorImg = None
largeResetOffImg = None
largeResetOnImg = None

# Tk stores image names, so keep the Python image objects alive with the theme.
antenna_images = []
antenna_button_icon = None

menu_images = []
shutdown_icon = None

def rounded_surface(face, edge, corner_color, radius=None):
    # A nine-slice border keeps the corners round as the touch target grows.
    tile = Image.new("RGB", (32, 32), corner_color)
    draw = ImageDraw.Draw(tile)
    for inset, color in ((0, edge), (2, face)):
        box = (inset, inset, 31 - inset, 31 - inset)
        if radius is not None:
            corner = max(1, radius - inset)
            left, top, right, bottom = box
            for x in (left, right - 2 * corner):
                for y in (top, bottom - 2 * corner):
                    draw.ellipse((x, y, x + 2 * corner, y + 2 * corner), fill=color)
            draw.rectangle((left + corner, top, right - corner, bottom), fill=color)
            draw.rectangle((left, top + corner, right, bottom - corner), fill=color)
            continue
        draw.ellipse(box, fill=color)
        draw.rectangle((15, inset, 16, 31 - inset), fill=color)
        draw.rectangle((inset, 15, 31 - inset, 16), fill=color)
    return ImageTk.PhotoImage(tile)


def init_menu_style(style, font):
    background = style.lookup("TFrame", "background")
    normal = rounded_surface("#391d20", "#ff5147", background)
    pressed = rounded_surface("#66282a", "#ff8f87", background)
    menu_images.extend((normal, pressed))
    style.element_create("Menu.surface", "image", normal, ("pressed", pressed),
                         border=15, padding=2, sticky="nsew")
    style.layout("TouchMenu.TButton", [("Menu.surface", {"sticky": "nsew", "children": [
        ("Button.focus", {"sticky": "nsew", "children": [
            ("Button.label", {"sticky": "nsew"})]})]})])
    style.configure("TouchMenu.TButton", foreground="#ff8f87", font=font, anchor="center")
    style.map("TouchMenu.TButton", foreground=[("pressed", "#ffffff"), ("active", "#ff8f87")])
    shutdown = rounded_surface("#17232c", "#738b99", background)
    shutdown_pressed = rounded_surface("#253742", "#a8bdc8", background)
    menu_images.extend((shutdown, shutdown_pressed))
    style.element_create("Shutdown.surface", "image", shutdown, ("pressed", shutdown_pressed),
                         border=15, padding=2, sticky="nsew")
    style.layout("TouchShutdown.TButton", [("Shutdown.surface", {"sticky": "nsew", "children": [
        ("Button.focus", {"sticky": "nsew", "children": [
            ("Button.label", {"sticky": "nsew"})]})]})])
    style.configure("TouchShutdown.TButton", foreground="#ffffff", font=font, anchor="center")
    style.map("TouchShutdown.TButton", foreground=[("pressed", "#ffffff"), ("active", "#ffffff")])


panel_images = []

def init_dashboard_styles(style):
    style.configure("Dashboard.TFrame", background="#0A1015")
    style.layout("DashboardPanel.TFrame", [("Frame.border", {"sticky": "nsew", "children": [("Frame.padding", {"sticky": "nsew"})]})])
    style.configure("DashboardPanel.TFrame", background="#121b24",
                    bordercolor="#3b5263", borderwidth=1, relief="solid")
    style.configure("DashboardTitle.TLabel", background="#121b24", foreground="#e9f0f4",
                    font=("Helvetica", -19, "bold"))
    style.configure("TunerSurface.TFrame", background="#0c1319", borderwidth=0, relief="flat")
    style.configure("DashboardStatus.TLabel", background="#121b24", foreground="#8c9aa6",
                    font=("Helvetica", -12, "bold"))
    style.configure("AmplifierBody.TFrame", background="#0c1319", borderwidth=0, relief="flat")
    style.configure("DashboardMode.TLabel", background="#0c1319", foreground="#35BDF3",
                    font=("Helvetica", -34, "bold"))
    style.configure("DashboardModeDot.TLabel", background="#121b24", foreground="#35BDF3",
                    font=("Helvetica", -48, "bold"))
    style.configure("Active.DashboardStatus.TLabel", background="#121b24",
                    foreground="#35BDF3", font=("Helvetica", -12, "bold"))
    style.configure("DashboardDetail.TLabel", background="#121b24", foreground="#49A99C",
                    font=("Helvetica", -14, "bold"))
    style.configure("DashboardSegment.TLabel", background="#121b24", foreground="#c5d5de",
                    font=("Helvetica", -14, "bold"))
    style.configure("DashboardFrequency.TLabel", background="#121b24", foreground="#35BDF3",
                    font=("Helvetica", -29, "bold"))
    style.configure("DashboardButton.TButton", background="#12384a", foreground="#ffffff",
                    bordercolor="#35BDF3", lightcolor="#35BDF3", darkcolor="#35BDF3",
                    font=("Helvetica", -16, "bold"), padding=6)
    style.map("DashboardButton.TButton", foreground=[("disabled", "#75818a")])
    style.configure("SecondaryDashboardButton.TButton", background="#1b2935",
                    foreground="#ffffff", bordercolor="#526878", padding=4,
                    font=("Helvetica", -13, "bold"))
    style.configure("ActiveDashboardButton.TButton", background="#12384a",
                    foreground="#ffffff", bordercolor="#35BDF3", padding=4,
                    font=("Helvetica", -13, "bold"))
    for name, face, border in (
        ("PrimaryDashboardButton", "#124742", "#49A99C"),
        ("SecondaryDashboardButton", "#1b2935", "#526878"),
        ("ActiveDashboardButton", "#12384a", "#35BDF3"),
        ("ResetDashboardButton", "#1e252b", "#596168"),
        ("ResetActiveDashboardButton", "#12384a", "#35BDF3"),
        ("StandbyToggle", "#063943", "#00c8db"),
        ("OperateToggle", "#3a080b", "#ff171c"),
    ):
        surface = rounded_surface(face, border,
                                  "#0c1319" if name.endswith("Toggle") or name.startswith("Reset") else "#121b24",
                                  radius=6 if name.startswith("Reset") else None)
        panel_images.append(surface)
        element = name + ".surface"
        style.element_create(element, "image", surface, border=15, padding=3, sticky="nsew")
        label_style = name + ".TLabel"
        style.layout(label_style, [(element, {"sticky": "nsew", "children": [
            ("Label.label", {"sticky": "nsew"})]})])
        style.configure(label_style, foreground="#ffffff", anchor="center",
                        font=("Helvetica", -16, "bold"), padding=(5, 6), borderwidth=2)
        style.map(label_style, foreground=[("disabled", "#75818a")])
    for reset_style in ("ResetDashboardButton.TLabel", "ResetActiveDashboardButton.TLabel"):
        style.configure(reset_style, width=10, padding=(12, 6))
    style.configure("SchematicValue.TLabel", background="#121b24", foreground="#ffffff",
                    font=("Helvetica", -15, "bold"))

    style.configure("StandbyToggle.TLabel", font=("Helvetica", -29, "bold"), padding=(12, 15),
                    background="#063943", foreground="#00c8db")
    style.configure("OperateToggle.TLabel", font=("Helvetica", -29, "bold"), padding=(12, 15),
                    background="#3a080b", foreground="#ffffff")


    for label in ("DashboardTitle", "DashboardDetail", "DashboardSegment", "DashboardFrequency", "SchematicValue"):
        style.configure(label + ".TLabel", background="#0c1319")
    style.configure("DashboardFrequency.TLabel", font=("Helvetica", -35, "bold"))
    style.configure("PrimaryDashboardButton.TLabel", foreground="#A6F3E8", font=("Helvetica", -21, "bold"))

def menu_button(parent, command):
    return ttk.Button(parent, text="\u2630  Menu", style="TouchMenu.TButton",
                      width=10, padding=(8, 8), command=command)


def shutdown_button(parent, command):
    global shutdown_icon
    if shutdown_icon is None:
        size = 24
        shutdown_icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(shutdown_icon)
        draw.ellipse((3, 3, 21, 21), outline="#ffffff", width=2)
        draw.rectangle((9, 1, 15, 7), fill=(0, 0, 0, 0))
        draw.line((12, 1, 12, 12), fill="#ffffff", width=2)
        shutdown_icon = ImageTk.PhotoImage(shutdown_icon)
    return ttk.Button(parent, text="Shut Down", image=shutdown_icon,
                      compound="left", style="TouchShutdown.TButton",
                      width=12, padding=(6, 6), command=command)


def init_antenna_style(style, font):
    global antenna_button_icon
    backgrounds = []
    icons = []
    corner_color = style.lookup("TFrame", "background")
    for face, edge, ink, selected in (
        ("#15242f", "#526878", "#c5d5de", False),
        ("#12384a", "#35bdf3", "#35bdf3", True),
        ("#1e5067", "#9be3ff", "#ffffff", True),
        ("#151a1e", "#303a41", "#75818a", False),
    ):
        backgrounds.append(rounded_surface(face, edge, corner_color))

        icon = Image.new("RGBA", (96, 96))
        pen = ImageDraw.Draw(icon)
        pen.line([(20, 79), (41, 35), (62, 79), (20, 79)], fill=ink, width=6)
        pen.line([(33, 57), (54, 69)], fill=ink, width=5)
        pen.ellipse((35, 25, 47, 37), fill=ink)
        for radius in (15, 25):
            box = (41-radius, 31-radius, 41+radius, 31+radius)
            pen.arc(box, 135, 225, fill=ink, width=5)
            pen.arc(box, 315, 405, fill=ink, width=5)
        if selected:
            pen.line([(64, 48), (73, 57), (91, 35)], fill=ink, width=7)
        icons.append(ImageTk.PhotoImage(icon.resize((30, 30), Image.LANCZOS)))
    antenna_images.extend(backgrounds + icons)
    style.element_create("Antenna.surface", "image", backgrounds[0],
                         ("disabled", backgrounds[3]), ("pressed", backgrounds[2]),
                         ("selected", backgrounds[1]), border=15, padding=2, sticky="nsew")
    style.layout("Antenna.Toolbutton", [("Antenna.surface", {"sticky": "nsew", "children": [
        ("Toolbutton.focus", {"sticky": "nsew", "children": [
            ("Toolbutton.label", {"sticky": "nsew"})]})]})])
    antenna_button_icon = (icons[0], "disabled", icons[3], "pressed", icons[2], "selected", icons[1])
    style.configure("Antenna.Toolbutton", anchor="center", font=font, foreground="#e9f0f4",
                    compound="left", padding=(8, 5))
    style.map("Antenna.Toolbutton", foreground=[("disabled", "#75818a"), ("selected", "#ffffff")])

def initThemes(app):
    global style
    style = ttk.Style()
    defaultBgColor = style.lookup("TFrame", "background")

    standardFont = tkfont.Font(family="Lato")
    font_very_tiny = copyFontWithOptions(standardFont, size=9)
    font_tiny_bold = copyFontWithOptions(standardFont, size=12, weight="bold")
    font_small_bold = copyFontWithOptions(standardFont, size=14, weight="bold")
    font_medium_bold = copyFontWithOptions(standardFont, size=16, weight="bold")
    font_large_bold = copyFontWithOptions(standardFont, size=18, weight="bold")
    font_huge_bold = copyFontWithOptions(standardFont, size=20, weight="bold")
    font_very_huge_bold = copyFontWithOptions(standardFont, size=24, weight="bold")
    font_giant_bold = copyFontWithOptions(standardFont, size=30, weight="bold")
    font_very_huge = copyFontWithOptions(standardFont, size=24)
    font_large = copyFontWithOptions(standardFont, size=18)


    style.theme_create("custom_dark", parent="clam")
    style.theme_use("custom_dark")

    # Main
    style.configure("TFrame", background="#000000")
    style.configure("TButton", font=getStyleFontFromTkFont(font_small_bold), background="#000000", foreground="#ffffff", anchor="CENTER")
    style.configure("Huge.TButton", font=getStyleFontFromTkFont(font_very_huge_bold))
    style.configure("Button.Huge.TButton", borderwidth=5, relief="groove", anchor="CENTER", background='#888888', foreground="#000000")
    style.configure("TLabel", font=getStyleFontFromTkFont(font_small_bold), background="#000000", foreground="#ffffff")
    style.configure("Huge.TLabel", font=getStyleFontFromTkFont(font_very_huge_bold))
    style.configure("Scale.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Huge.Scale.TLabel", font=getStyleFontFromTkFont(font_very_huge_bold))
    style.configure("Value.Scale.TLabel", font=getStyleFontFromTkFont(font_medium_bold))
    style.configure("Value.Huge.Scale.TLabel", font=getStyleFontFromTkFont(font_huge_bold))
    style.configure("Status.TLabel", foreground="#ff0000", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Amplifier.Status.TLabel", background="#0c1319", foreground="#ff0000")
    style.configure("Huge.Status.TLabel", foreground="#ff0000", font=getStyleFontFromTkFont(font_giant_bold))
    style.configure("Large.OperatingButton.TLabel", font=getStyleFontFromTkFont(font_huge_bold))
    style.configure("Filter.TLabel", background="#e6d875", foreground="#000000", font=getStyleFontFromTkFont(font_tiny_bold))
    style.map("Filter.TLabel", background=[("active", "#b36f19")])
    init_antenna_style(style, getStyleFontFromTkFont(font_medium_bold))
    init_menu_style(style, getStyleFontFromTkFont(font_medium_bold))
    init_dashboard_styles(style)
    style.configure("Selected.Antenna.Toolbutton.TFrame", background='#666666')
    style.configure("Antenna.Toolbutton.TLabel", background='#666666',
                    font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Selected.Antenna.Toolbutton.TLabel", foreground='#ffff00')

    style.configure("Reading.TFrame", background="#121b24")
    style.configure("Caption.Reading.TLabel", background="#121b24", foreground="#d7a84a",
                    font=("Helvetica", -13, "bold"))
    style.configure("Value.Reading.TLabel", background="#121b24", foreground="#35bdf3",
                    font=("Helvetica", -20, "bold"))

    style.configure("Band.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Yellow.Band.TLabel", foreground="#ffff00")
    style.configure("Hardware.TLabel", padding=(10, 0))
    style.configure("Green.Hardware.TLabel", foreground="#00ff00")
    style.configure("Yellow.Hardware.TLabel", foreground="#ffff00")
    style.configure("Red.HardwareStat.TLabel", foreground="#00ff00")
    style.configure("Menu.TLabel", foreground="#ff0000", borderwidth=1, bordercolor="#ff0000", relief="solid")
    style.configure("Device.TLabel", font=("Helvetica", -21, "bold"), foreground="#D7A84A", background="#0A1015")
    style.configure("Drive.TLabel", font=("Helvetica", -15, "bold"),
                    foreground="#D7A84A", background="#0A1015")
    style.configure("Callsign.TLabel", background="#0A1015", foreground="#62D7E8",
                    font=("Helvetica", -24, "bold"), anchor="center")
    style.configure("Custom.Device.TLabel", font=getStyleFontFromTkFont(font_huge_bold), foreground="#ffff00")
    style.configure("Interface.TLabel", font=getStyleFontFromTkFont(font_large_bold), foreground="#00ff00")
    style.configure("Warning.Status.TLabel", foreground="#ffff00")
    style.configure("Warning.Huge.Status.TLabel", foreground="#ffff00")
    style.configure("Active.Status.TLabel",  foreground="#00ff00")
    style.configure("Inactive.Status.TLabel", foreground="#000000")
    style.configure("Frequency.TLabel", font=getStyleFontFromTkFont(font_huge_bold))
    style.configure("Header.Tuner.TLabel", font=getStyleFontFromTkFont(font_tiny_bold), foreground="#00ff00")
    style.configure("Invisible.Header.Tuner.TLabel", font=getStyleFontFromTkFont(font_tiny_bold), foreground="#000000")
    style.configure("NeighborSegment.Header.Tuner.TLabel", font=getStyleFontFromTkFont(font_tiny_bold), foreground="#ffff00")
    style.configure("K.Header.Tuner.TButton", font=getStyleFontFromTkFont(font_very_huge_bold))
    style.map("K.Header.Tuner.TButton", foreground=[('disabled', "#000000"), ('!disabled', "#bbbbbb")])
    style.configure("Auto.Mode.Header.Tuner.TLabel", font=getStyleFontFromTkFont(font_small_bold), background="#00a9ad", foreground="#071017", padding=(12, 4))
    style.configure("Manual.Mode.Header.Tuner.TLabel", font=getStyleFontFromTkFont(font_small_bold), background="#121b24", foreground="#35BDF3", padding=(12, 4))
    style.map("Adjust.Tuner.TButton", foreground=[('disabled', "#000000"), ('!disabled', "#bbbbbb")])
    style.configure("NotTuned.Tuner.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Setting.Tuner.TLabel")
    style.configure("Button.Tuner.TLabel", background="#ac6c17")
    style.configure("Small.Button.Tuner.TLabel", font=getStyleFontFromTkFont(font_medium_bold))
    style.configure("Disabled.Small.Button.Tuner.TLabel", foreground="#666666")
    style.configure("Big.Button.Tuner.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Highlight.Big.Button.Tuner.TLabel", background="#d2923d")
    style.configure("Disabled.Big.Button.Tuner.TLabel", foreground="#666666")
    style.configure("VersionAndCopyright.TLabel", font=("Helvetica", -15, "bold"), foreground="#ff8f87", background="#0A1015")
    style.configure("OperatingButton.TLabel", foreground="#ffff00")
    style.configure("Red.OperatingButton.TLabel", foreground="#ff0000")

    side = 150
    img = Image.open("resources/button_red.ico")
    global largeStandbyImg
    largeStandbyImg = ImageTk.PhotoImage(img.resize((200, 200), Image.ANTIALIAS))
    img = img.resize((side, side), Image.ANTIALIAS)
    global standbyImg
    standbyImg = ImageTk.PhotoImage(img)
    img = Image.open("resources/button_green.ico")
    global largeOperateImg
    largeOperateImg = ImageTk.PhotoImage(img.resize((200, 200), Image.ANTIALIAS))
    img = img.resize((side, side), Image.ANTIALIAS)
    global operateImg
    operateImg = ImageTk.PhotoImage(img)
    style.configure("Standby.OperatingButton.TLabel", image=standbyImg, foreground="#ff0000")
    style.configure("Operate.OperatingButton.TLabel", image=operateImg, foreground="#00ff00")
    style.configure("Standby.Large.OperatingButton.TLabel", image=largeStandbyImg, foreground="#ff0000")
    style.configure("Operate.Large.OperatingButton.TLabel", image=largeOperateImg, foreground="#00ff00")
    # Tunemode Disabled Img
    img = Image.open("resources/button_indigo_pressed.ico")
    img = img.resize((side, side), Image.ANTIALIAS)
    global tunemodeDisabledImg
    tunemodeDisabledImg = ImageTk.PhotoImage(img)
    # Tunemode Off Img
    img = Image.open("resources/button_blue_pressed.ico")
    img = img.resize((side, side), Image.ANTIALIAS)
    global tunemodeOffImg
    tunemodeOffImg = ImageTk.PhotoImage(img)
    # Tunemode On Img
    img = Image.open("resources/button_blue_hover.ico")
    img = img.resize((side, side), Image.ANTIALIAS)
    global tunemodeOnImg
    tunemodeOnImg = ImageTk.PhotoImage(img)
    style.configure("Disabled.Tunemode.OperatingButton.TLabel", image=tunemodeDisabledImg)
    style.configure("Off.Tunemode.OperatingButton.TLabel", image=tunemodeOffImg)
    style.configure("On.Tunemode.OperatingButton.TLabel", image=tunemodeOnImg)
    side = 65
    # Reset On Img
    img = Image.open("resources/button_green_hover.ico")
    global largeResetOnImg
    largeResetOnImg = ImageTk.PhotoImage(img.resize((200, 200), Image.ANTIALIAS))
    img = img.resize((side, side), Image.ANTIALIAS)
    global resetOnImg
    resetOnImg = ImageTk.PhotoImage(img)
    # Reset Off Img
    img = Image.open("resources/button_green_pressed.ico")
    global largeResetOffImg
    largeResetOffImg = ImageTk.PhotoImage(img.resize((200, 200), Image.ANTIALIAS))
    img = img.resize((side, side), Image.ANTIALIAS)
    global resetOffImg
    resetOffImg = ImageTk.PhotoImage(img)
    # Reset Error Img
    img = Image.open("resources/button_red.ico")
    global largeResetErrorImg
    largeResetErrorImg = ImageTk.PhotoImage(img.resize((200, 200), Image.ANTIALIAS))
    img = img.resize((side, side), Image.ANTIALIAS)
    global resetErrorImg
    resetErrorImg = ImageTk.PhotoImage(img)
    style.configure("Off.Reset.OperatingButton.TLabel", image=resetOffImg)
    style.configure("On.Reset.OperatingButton.TLabel", image=resetOnImg)
    style.configure("Off.Reset.Large.OperatingButton.TLabel", image=largeResetOffImg)
    style.configure("On.Reset.Large.OperatingButton.TLabel", image=largeResetOnImg)
    style.map("Reset.OperatingButton.TLabel", image=[('alternate', resetErrorImg)])
    style.map("Reset.Large.OperatingButton.TLabel", image=[('alternate', largeResetErrorImg)])

    # Menu

    # radio button
    img = Image.open("resources/radiobutton_empty.png")
    global radiobuttonEmpty
    radiobuttonEmpty = ImageTk.PhotoImage(img)
    img = Image.open("resources/radiobutton_selected.png")
    global radiobuttonSelected
    radiobuttonSelected = ImageTk.PhotoImage(img)

    global blueRadiobuttonEmpty
    img = Image.open("resources/radiobutton_empty_#344b98.png")
    blueRadiobuttonEmpty = ImageTk.PhotoImage(img)
    global blueRadiobuttonSelected
    img = Image.open("resources/radiobutton_selected_#344b98.png")
    blueRadiobuttonSelected = ImageTk.PhotoImage(img)

    # checkbox
    img = Image.open("resources/checkbox_empty.png")
    global checkboxEmpty
    checkboxEmpty = ImageTk.PhotoImage(img)
    img = Image.open("resources/checkbox_selected.png")
    global checkboxSelected
    checkboxSelected = ImageTk.PhotoImage(img)

    # up, top
    img = Image.open("resources/up.png")
    global upIcon
    global downIcon
    upIcon = ImageTk.PhotoImage(img)
    downIcon = ImageTk.PhotoImage(img.rotate(180))
    img = Image.open("resources/top.png")
    global topIcon
    global bottomIcon
    topIcon = ImageTk.PhotoImage(img)
    bottomIcon = ImageTk.PhotoImage(img.rotate(180))


    img = Image.open("resources/trash_32.png")
    global trashIcon
    trashIcon = ImageTk.PhotoImage(img)
    style.theme_create("menu", parent="clam")
    style.theme_use("menu")
    # Set the default colors
    style.configure("TLabel", background=defaultBgColor)
    style.configure("TFrame", background=defaultBgColor)
    style.configure("TButton", background=defaultBgColor)
    style.configure("TCheckbutton", background=defaultBgColor)
    style.configure("TNotebook", background=defaultBgColor)

    style.configure("Separator.TFrame", background="#888888")

    style.configure("Keyboard.TLabel", borderwidth=1, relief="groove", font=getStyleFontFromTkFont(font_very_huge))

    style.configure("TLabel", font=getStyleFontFromTkFont(font_small_bold))
    style.configure("Error.TLabel",  foreground="#ff0000")
    style.configure("VeryHuge.TLabel", font=getStyleFontFromTkFont(font_very_huge))
    style.map("Disableble.VeryHuge.TLabel", foreground=[("disabled", "#888888")])
    style.configure("Antenna.Config.TEntry", foreground="#344b98")
    style.configure("Antenna.TLabel", foreground="#344b98")
    style.configure("AntennaCount.TLabel", font=getStyleFontFromTkFont(font_huge_bold), foreground="#344b98")
    style.configure("TButton", font=getStyleFontFromTkFont(font_small_bold))
    style.configure("AntennaCount.TButton", font=getStyleFontFromTkFont(font_huge_bold))
    style.configure("Settings.TButton", borderwidth=5, relief="groove", anchor="CENTER")
    style.map("Settings.TButton", foreground=[("disabled", "#888888"), ("", "#344b98")])
    style.map("Responding.Settings.TButton", background=[("alternate", "#BED998")])
    style.map("OnOff.Settings.TButton", foreground=[("alternate", "#ff0000"), ("disabled", "#ff0000"), ("", "#00ff00")])  # TODO remove red color for disabled
    style.configure("Trash.Settings.TButton", image=trashIcon, padding=5)
    style.configure("TNotebook", tabmargins=(20, 5, 20, 0))
    style.configure("TNotebook.Tab", font=getStyleFontFromTkFont(font_medium_bold), padding=(20, 5))
    style.configure("Small.Menu.TNotebook.Tab", font=getStyleFontFromTkFont(font_small_bold))

    # Poti Configuration
    style.configure("Poti.TFrame", background="#4444ff", borderwidth=5, relief="groove")
    style.configure("Value.Poti.TLabel", font=getStyleFontFromTkFont(font_very_huge_bold), background="#4444ff", foreground="#ffffff")
    style.configure("Label.Poti.TLabel", background="#4444ff", foreground="#ffffff")

    # Offset Calibration
    style.configure("Calibration.TFrame", borderwidth=5, relief="groove")
    style.configure("Sub.Calibration.TFrame", borderwidth=0, relief="flat")
    style.map("Calibration.TFrame", background=[("disabled", "#cccccc"), ("", "#ffffff")],)
    style.configure("ColumnHeader.Calibration.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Value.Calibration.TLabel", font=getStyleFontFromTkFont(font_very_huge_bold))
    style.map("Value.Calibration.TLabel",
              background=[("disabled", "#cccccc"), ("", "#ffffff")],
              foreground=[("disabled", "#888888"), ("", "#000000")])
    style.configure("Label.Calibration.TLabel")
    style.map("Label.Calibration.TLabel",
              background=[("disabled", "#cccccc"), ("", "#ffffff")],
              foreground=[("disabled", "#888888"), ("", "#000000")])
    style.configure("Calibration.TButton", font=getStyleFontFromTkFont(font_huge_bold))
    style.map("Calibration.TButton",
              background=[("disabled", "#cccccc")],
              foreground=[("disabled", "#888888"), ("", "#000000")])
    style.configure("Label.ValueDisplay.Calibration.TLabel", font=getStyleFontFromTkFont(font_large_bold))
    style.configure("Value.ValueDisplay.Calibration.TLabel", font=getStyleFontFromTkFont(font_large_bold))

    # VNC
    style.configure("IP.TLabel", foreground="#666666")

    # Update
    style.configure("VersionType.Update.TLabel", font=getStyleFontFromTkFont(font_very_huge_bold))

    # Interface
    style.configure('TRadiobutton', font=getStyleFontFromTkFont(font_very_huge), indicatorsize=0)
    style.map('TRadiobutton', foreground=[('disabled', "#888888")],
              image=[("selected", radiobuttonSelected), ("", radiobuttonEmpty)])


    style.configure('TCheckbutton', font=getStyleFontFromTkFont(font_very_huge), indicatorsize=0)
    style.map('TCheckbutton', foreground=[('disabled', "#888888")],
              image=[("selected", checkboxSelected), ("", checkboxEmpty)])

    style.map('Radiobuttonlike.TCheckbutton', image=[("selected", radiobuttonSelected), ("", radiobuttonEmpty)])
    style.map('Antenna.Radiobuttonlike.TCheckbutton', image=[("selected", blueRadiobuttonSelected), ("", blueRadiobuttonEmpty)])

    style.configure('Small.TRadiobutton', font=getStyleFontFromTkFont(font_large))
    style.configure('Small.TCheckbutton', font=getStyleFontFromTkFont(font_large))

    default_combo_foreground = style.lookup("TCombobox", "foreground")
    style.configure("TCombobox", font=getStyleFontFromTkFont(font_very_huge), background=defaultBgColor,
                    selectbackground=defaultBgColor,
                    fieldbackground=defaultBgColor, arrowsize=60, padding=5, arrowcolor='green')
    style.map("TCombobox", selectforeground=[('!disabled', default_combo_foreground), ('disabled', 'grey')],
                    foreground=[('!disabled', default_combo_foreground), ('disabled', 'grey')],
              arrowcolor=[('!disabled', 'black'), ('disabled', 'grey')])
    app.option_add("*TCombobox*Listbox.font", getStyleFontFromTkFont(font_very_huge))
    app.option_add("*TCombobox.font", getStyleFontFromTkFont(font_very_huge))
    app.option_add("*TCombobox*Listbox.background", defaultBgColor)
    style.configure('Vertical.TScrollbar', width=60)
    style.configure('Vertical.TScrollbar', arrowsize=60)
    style.configure('Status.TEntry', fieldbackground=defaultBgColor, padding=5)
    style.map('Status.TEntry', foreground=[ ('alternate', 'black'), ('invalid', 'red'), ('!invalid', 'green')])

    style.configure('Config.TEntry', padding=5)
    style.map('Validated.Config.TEntry', foreground=[('invalid', 'red'), ('!invalid', 'green')])

    style.map('ValidationError.TLabel', foreground=[('!alternate', 'red'), ('alternate', defaultBgColor)])

    style.configure('WithoutArrows.TSpinbox', arrowsize=0, padding=5)
    style.configure('WithoutArrowsSpinboxArrow.Settings.TButton', font=getStyleFontFromTkFont(font_large_bold), padding=(15, 0))
    style.map("WithoutArrowsSpinboxArrow.Settings.TButton", foreground=[("!disabled", "#000000")])

    style.configure('Top.Settings.TButton', image=topIcon)
    style.configure('Up.Settings.TButton', image=upIcon)
    style.configure('Down.Settings.TButton', image=downIcon)
    style.configure('Bottom.Settings.TButton', image=bottomIcon)

def useDarkTheme():
    global style
    style.theme_use("custom_dark")


def useMenuTheme():
    global style
    style.theme_use("menu")

def getCurrentTheme():
    global style
    return style.theme_use()

def useTheme(theme):
    global style
    style.theme_use(theme)
