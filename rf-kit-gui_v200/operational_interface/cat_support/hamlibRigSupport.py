from abc import ABC, abstractmethod

from operational_interface.cat_support.supported_manufacturer import SupportedManufacturer
from operational_interface.cat_support.supported_rig import SupportedRig


class HamlibRigSupport(ABC):

    def __init__(self, rig_model, hamlib_rig, resolve_rig_error_function, tx_vfo):
        self.rigModel: SupportedRig = rig_model
        self.hamlibRig = hamlib_rig
        self.resolveRigErrorFunction = resolve_rig_error_function
        self.txVfo = tx_vfo

    def open(self):
        self.hamlibRig.open()
        if self.hamlibRig.error_status != 0:
            return False, self.resolveRigErrorFunction(self.hamlibRig.error_status)
        return True, None

    def get_frequency(self):
        return self._get_frequency_legacy() \
            if self.rigModel.manufacturer is SupportedManufacturer.MICROHAM \
            else self._get_frequency()

    def _get_frequency(self):
        frequency = self.hamlibRig.get_freq(self.txVfo)
        if self.hamlibRig.error_status != 0:
            return False, None, self.resolveRigErrorFunction(self.hamlibRig.error_status)
        if frequency < 1:  # fallback
            frequency = self.hamlibRig.get_freq()
            if self.hamlibRig.error_status != 0:
                return False, None, self.resolveRigErrorFunction(self.hamlibRig.error_status)

        return True, frequency, None


    def _get_frequency_legacy(self):
        frequency = self.hamlibRig.get_freq()
        if self.hamlibRig.error_status != 0:
            return False, None, self.resolveRigErrorFunction(self.hamlibRig.error_status)

        return True, frequency, None

    def close(self):
        self.hamlibRig.close()
        if self.hamlibRig.error_status != 0:
            return False, self.resolveRigErrorFunction(self.hamlibRig.error_status)
        return True, None


CAT_USB_PORT = "/dev/serial/by-path/platform-fd500000.pcie-pci-0000:01:00.0-usb-0:1.4:1.0-port0"
