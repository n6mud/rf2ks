from enum import Enum

from config import Config
from customlogging import log
from operational_interface.cat_support.supported_manufacturer import SupportedManufacturer

from operational_interface.cat_support.catPoller import CatPoller, ThreadSafeValue
from operational_interface.cat_support.catTester import test_frequency


class CATInterface:

    def __init__(self, operational_interface_control):
        self.operationalInterfaceControl = operational_interface_control
        self.threadSafeValue = ThreadSafeValue()
        self.rigData = None
        self.pollerProcess = None
        self.isOpen = False
        self.init_rig_data_if_configured()

    def init_rig_data_if_configured(self):
        saved_rig_model =  Config.get_instance().catConfig.rig
        saved_baud_rate =  Config.get_instance().catConfig.baudRate
        if saved_rig_model is not None and saved_baud_rate is not None:
            self.rigData = {"model": saved_rig_model, "baud_rate": saved_baud_rate}

    def test_rig_and_baud_rate(self, rig, baud_rate):
        if rig is None or baud_rate is None:
            return None

        was_open = self.isOpen
        if was_open:
            self.stop_poller()
        test_hamlib_rig = {"model": rig, "baud_rate": baud_rate}
        frq = test_frequency(test_hamlib_rig)
        log(f"frequency test result for {test_hamlib_rig}: {frq}")
        if was_open:
            self.start_poller()
        return frq

    def set_rig_and_baud_rate(self, rig, baud_rate):
        was_open = self.isOpen
        if was_open:
            self.stop_poller()
        self.rigData = {"model": rig, "baud_rate": baud_rate}
        if was_open:
            self.start_poller()

    def get_frequency(self):
        return self.threadSafeValue.get(4)

    def reset_frequency(self):
        self.threadSafeValue.set(None)

    def start_poller(self):
        self.isOpen = True
        if self.pollerProcess is None:
            self.pollerProcess = CatPoller(self.rigData, self.threadSafeValue)
        self.pollerProcess.start()

    def stop_poller(self):
        self.isOpen = False
        if self.pollerProcess is not None and self.pollerProcess.is_alive():
            self.pollerProcess.stop()
        self.pollerProcess = None

    def is_configured(self):
        return self.rigData is not None
