from enum import Enum
from tkinter import *

from customlogging import log
from interface import InterfaceWrapper, InterfaceException
from config import Config
from display import Display
from enums import Generation, Company
from sleepTimer import SleepTimer

BAND_VALUES = [6, 10, 12, 15, 17, 20, 30, 40, 60, 80, 160]
BANDS = [str(value) + "m" for value in BAND_VALUES]


class ControllerVersionException(Exception):
    def __init__(self, min_version, actual_version):
        self.minVersion = min_version
        self.actualVersion = actual_version


class Data:

    instance = None

    class TunerState(Enum):

        BYPASS = 0
        MANUAL = 1
        AUTO_TUNING = 2
        AUTO = 3
        OFF = 4
        AUTO_TUNING_FROM_AUTO = 5

    class ErrorState(Enum):

        NONE = 0
        HIGH_ANTENNA_REFLECTION = 1
        HIGH_CURRENT = 2
        HIGH_INPUT_POWER = 3
        SEVERE_ERROR_LPF = 4
        WRONG_FREQUENCY = 5
        NO_INTERNAL_HIGH_VOLTAGE = 6
        OVERHEATING = 7
        NOT_TUNED = 8
        HIGH_OUTPUT_POWER = 9
        HIGH_SWR = 10

        def __str__(self):
            if self == self.HIGH_ANTENNA_REFLECTION:
                return "High Antenna Reflection"
            if self == self.HIGH_CURRENT:
                return "High Current"
            if self == self.HIGH_INPUT_POWER:
                return "High Input Power"
            if self == self.SEVERE_ERROR_LPF:
                return "Severe Error LPF"
            if self == self.WRONG_FREQUENCY:
                return "Wrong Frequency"
            if self == self.NO_INTERNAL_HIGH_VOLTAGE:
                return "No internal high voltage"
            if self == self.OVERHEATING:
                return "Overheating"
            if self == self.HIGH_OUTPUT_POWER:
                return "High Output Power"
            if self == self.HIGH_SWR:
                return "High SWR"
            return ""

    class Vars:

        def __init__(self, company, generation):
            # Device
            self.deviceName = StringVar(value=generation.display_str(company))

            self.version = StringVar()

            self.status = StringVar()

            self.P_F = StringVar()
            self.P_dF = StringVar()
            self.P_dAF = StringVar()
            self.P_dR = StringVar()

            # Tuner
            self.f_m = StringVar()
            self.segmentSize = StringVar()
            self.f_t = StringVar()
            self.f_t_tuner_text = StringVar()
            self.L = StringVar()
            self.C = StringVar()

            # Operational Parameters
            self.curAntenna = IntVar()
            self.curBand = StringVar()
            self.voltage = StringVar()
            self.current = StringVar()
            self.temperature = StringVar()
            self.useExtAntenna = IntVar()
            self.curExtAntennaNumberString = StringVar()

            # Scale
            self.forwardValueVar = StringVar()
            self.reflectedValueVar = StringVar()
            self.swrValueVar = StringVar()

            # Tuning
            self.autotune_return_loss_threshold_var = StringVar()
            self.is_10_12_15_m_gap_power_allowed_var = BooleanVar()

            # DAC
            self.dac_alc_output_var = IntVar()

    @classmethod
    def getInstance(cls):
        if cls.instance is None:
            cls.instance = Data()
        return cls.instance

    def __init__(self):
        self.guiVersion = 200
        self.minimumControllerVersion = 261

        self.version = self.init_and_check_controller_version()
        self.company = Company(InterfaceWrapper.getInstance().get_company())
        self.is_10_12_15_m_gap_power_allowed = 0
        self.voltage = 0.
        self.current = 0.
        self.temperature = 0.
        self.P_dF = 0.
        self.P_F = 0.
        self.max_P_F = 0.
        self.overall_max_P_F = 0.
        self.P_dAF = 0.
        self.P_AF = 0.
        self.P_dR = 0.
        self.P_R = 0.
        self.max_P_R = 0.
        self.overall_max_P_R = 0.
        self.SWR = 0
        self.max_SWR = 0
        self.overall_max_SWR = 0.
        self.f_m = 0
        self.filter = 0
        self.f_t = 0
        self.L = 0
        self.C = 0
        self.bypass = False
        self.K = 0
        self.PTT = False
        self.BIAS = False
        self.segmentSize = 0
        self.curBand = 0
        self.curAntenna = 0
        self.tunerState = self.TunerState.MANUAL
        self.inOperate = False
        self.errorState = self.ErrorState.NONE
        self.biasPercentage = 0.
        self.adjustment = 0

        self.autotune_return_loss_threshold = 0.
        self.dac_alc_output = 0

        self.useExternalAntenna = False

        self.generation = Generation(InterfaceWrapper.getInstance().get_generation())
        Display.get_instance().init_for_generation(self.generation)

        # Tkinter Variables
        self.vars = self.Vars(self.company, self.generation)

        # updateAll does not retrieve the default antennas nor the extAntennaHighLowActive, so we do it once here
        self.defaultAntennas = InterfaceWrapper.getInstance().get_default_antennas()
        self.externalAntennaHighLowActive = InterfaceWrapper.getInstance().get_ext_antenna_high_low_active()

        self.updateAll()
        Config.get_instance().ensure_consistency_with(self.defaultAntennas)

        self.fetchDataJob = None
        self.fetchJobMaster = None
        self.fetchWatchers = set()
        self.fetchEnd = None
        self.autoTuneSignalHandled = False

    def init_and_check_controller_version(self):
        actual_controller_version = InterfaceWrapper.getInstance().get_all_values()[0]
        if self.minimumControllerVersion > actual_controller_version:
            raise ControllerVersionException(self.minimumControllerVersion, actual_controller_version)
        return actual_controller_version

    def start_fetching(self, job_master):
        if self.fetchDataJob is not None:
            if self.fetchJobMaster == job_master:
                return
            else:
                self.stop_fetching()
        self.fetchJobMaster = job_master
        self.fetch_data_job()

    def stop_fetching(self):
        if self.fetchDataJob is None:
            return
        self.fetchJobMaster.after_cancel(self.fetchDataJob)
        self.fetchDataJob = None
        self.fetchJobMaster = None

    def register_fetch_watcher(self, watcher_callable):
        self.fetchWatchers.add(watcher_callable)

    def set_fetch_end(self, end_callable):
        self.fetchEnd = end_callable

    def unregister_fetch_watcher(self, watcher_callable):
        self.fetchWatchers.remove(watcher_callable)

    def fetch_data_job(self):
        try:  # TODO extra class for interface-calling jobs
            self.fetch_data_once()
        except InterfaceException as e:
            log("WARNING: interface error while getting values: " + str(e))
        self.fetchDataJob = self.fetchJobMaster.after(40, self.fetch_data_job)

    def fetch_data_once(self):
        self.updateAll()
        self.auto_tune_on_signal()
        for watcher in self.fetchWatchers:
            watcher()
        if self.fetchEnd is not None:
            self.fetchEnd()

    def auto_tune_on_signal(self):
        # Keep the latch through tuning, including temporary RF interruptions.
        # A manual tune also consumes this signal so it cannot trigger again.
        if self.tunerState in (self.TunerState.AUTO_TUNING, self.TunerState.AUTO_TUNING_FROM_AUTO):
            self.autoTuneSignalHandled = True
            return
        if self.P_F < 3:
            self.autoTuneSignalHandled = False
            return
        if (self.autoTuneSignalHandled or not Config.get_instance().autoTuneAndStore.get()
                or self.tunerState != self.TunerState.AUTO or self.inOperate or self.P_F > 30):
            return
        # Latch before sending; repeated polls must not issue another command.
        self.autoTuneSignalHandled = True
        InterfaceWrapper.getInstance().autotune()

    def updateBIASPercentage(self):
        self.biasPercentage = InterfaceWrapper.getInstance().get_offset_BIAS()

    def updateAll(self):
        self.updateAllValues()
        self.updateAllVars()

    def updateAllValues(self):
        result = InterfaceWrapper.getInstance().get_all_values()
        self.version = result[0]
        # deprecated
        self.is_10_12_15_m_gap_power_allowed = result[1]
        self.voltage = result[2]
        self.current = result[3]
        self.temperature = result[4]
        self.P_dF = result[5]
        self.P_F = result[6]
        self.P_dAF = result[7]
        self.P_AF = result[8]
        self.P_dR = result[9]
        self.P_R = result[10]
        self.SWR = result[11]
        self.f_m = result[12]
        self.filter = result[13]
        self.f_t = result[14]
        self.L = result[15]
        self.C = result[16]
        self.bypass = result[17]
        self.K = result[18]
        prevPTT = self.PTT
        self.PTT = result[19]
        self.BIAS = result[20]
        self.curBand = result[21]
        self.curAntenna = result[22]
        was_autotune = True if self.tunerState in (
        self.TunerState.AUTO_TUNING, self.TunerState.AUTO_TUNING_FROM_AUTO) else False
        self.tunerState = self.TunerState(result[23])
        is_autotune = True if self.tunerState in (
        self.TunerState.AUTO_TUNING, self.TunerState.AUTO_TUNING_FROM_AUTO) else False
        self.errorState = self.ErrorState(result[24])
        self.inOperate = result[25]
        self.adjustment = result[26]
        self.useExternalAntenna = result[27]

        self.autotune_return_loss_threshold = InterfaceWrapper.getInstance().get_autotune_return_loss_threshold()
        self.dac_alc_output = InterfaceWrapper.getInstance().get_dac_alc_output()

        if self.PTT:
            SleepTimer.get_instance().reset()
        else:
            self.P_dF = 0.
            self.P_F = 0.
            self.P_dAF = 0.
            self.P_AF = 0.
            self.P_dR = 0.
            self.P_R = 0.
            self.SWR = 1

        self.updateSegmentSize()

        new_ptt = True if not prevPTT and self.PTT else False
        autotune_end = True if was_autotune and not is_autotune else False
        self.updateMaxValues(new_ptt or autotune_end, autotune_end and not new_ptt)

    # init
    forward_series = [0, 0]
    reflected_series = [0, 0]
    swr_series = [0, 0]

    # parameter
    series_max_len = 5

    def update_series(self, data_series, new_value):
        if len(data_series) >= self.series_max_len:
            data_series.pop(0)
        data_series.append(new_value)

    def updateMaxValues(self, reset_overall, keep_last_when_reset_overall):
        if reset_overall and keep_last_when_reset_overall:
            last_forward = self.forward_series[-1]
            last_refl = self.reflected_series[-1]
            last_swr = self.swr_series[-1]
        self.update_series(self.forward_series, self.P_F)
        self.update_series(self.reflected_series, self.P_R)
        self.update_series(self.swr_series, self.SWR)

        self.max_P_F = max(self.forward_series)
        self.max_P_R = max(self.reflected_series)
        self.max_SWR = max(self.swr_series)

        self.overall_max_P_F = (
            max(last_forward, self.P_F) if keep_last_when_reset_overall else self.P_F) if reset_overall else max(
            self.overall_max_P_F, self.P_F)
        self.overall_max_P_R = (
            max(last_refl, self.P_R) if keep_last_when_reset_overall else self.P_R) if reset_overall else max(
            self.overall_max_P_R, self.P_R)
        self.overall_max_SWR = (
            max(last_swr, self.SWR) if keep_last_when_reset_overall else self.SWR) if reset_overall else max(
            self.overall_max_SWR, self.SWR)

    frequencyUnits = ["Hz", "kHz", "MHz", "GHz", "THz"]

    def getFrequencyString(self, frequency):
        return "{:d} kHz".format(int(frequency // 1000))
        unitIndex = 0
        while frequency > 1000 and unitIndex < (len(self.frequencyUnits) - 1):
            frequency /= 1000
            unitIndex += 1
        return "{:d} {:s}".format(int(frequency), self.frequencyUnits[unitIndex])

    def updateFrequency(self):
        self.f_m = InterfaceWrapper.getInstance().get_frequency()
        self.vars.f_m.set(self.getFrequencyString(self.f_m))
        if self.fetchDataJob is not None:
            self.fetchJobMaster.update_idletasks()

    def updateAllVars(self):
        self.vars.version.set("Ver. G{0:d}C{1:d} ©2026 by {2}".format(self.guiVersion, self.version, self.company))

        self.vars.status.set(self.errorState)

        self.vars.curBand.set(BANDS[self.curBand])
        self.vars.curAntenna.set(self.curAntenna)

        self.vars.P_F.set("{:.0f} W".format(self.P_F))
        self.vars.P_dF.set(str(self.P_dF))
        self.vars.P_dAF.set(str(self.P_dAF))
        self.vars.P_dR.set(str(self.P_dR))

        self.vars.voltage.set("{:.1f} V".format(self.voltage))
        self.vars.temperature.set("{:.1f} °C".format(self.temperature))
        self.vars.current.set("{:.1f} A".format(self.get_truncated_current()))

        self.vars.f_m.set(self.getFrequencyString(self.f_m))
        self.vars.segmentSize.set("Segment-Size: {:d} kHz".format(self.segmentSize))
        if self.f_t == 0:
            self.vars.f_t.set("")
            self.vars.f_t_tuner_text.set("")
        else:
            self.vars.f_t.set(self.getFrequencyString(self.f_t))
            self.vars.f_t_tuner_text.set("Adjustment ok!")
        self.vars.L.set("{:d} nH".format(self.L))
        self.vars.C.set("{:d} pF".format(self.C))

        self.vars.useExtAntenna.set(self.useExternalAntenna)
        if self.useExternalAntenna:
            self.vars.curExtAntennaNumberString.set(str(self.curAntenna + 1))  # only valid if useExtAntenna is true
        else:
            self.vars.curExtAntennaNumberString.set('')

        self.vars.forwardValueVar.set("({:.0f} W / {:.0f} W)".format(self.P_F, self.overall_max_P_F))
        self.vars.reflectedValueVar.set("({:.0f} W / {:.0f} W)".format(self.P_R, self.overall_max_P_R))
        self.vars.swrValueVar.set("({:.2f} / {:.2f})".format(self.SWR, self.overall_max_SWR))

        self.vars.autotune_return_loss_threshold_var.set("{:.1f}".format(self.autotune_return_loss_threshold))
        self.vars.dac_alc_output_var.set(self.dac_alc_output)
        self.vars.is_10_12_15_m_gap_power_allowed_var.set(self.is_10_12_15_m_gap_power_allowed)

    def get_truncated_current(self):
        return self.current if self.current >= 0.3 else 0.0

    filterSegmentSizes = [101, 75, 51, 25, 9, 9]

    def updateSegmentSize(self):
        self.segmentSize = self.filterSegmentSizes[self.filter]
