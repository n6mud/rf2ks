import os

from customlogging import log, log_exc
from operational_interface.cat_support.hamlibRigSupport import HamlibRigSupport, CAT_USB_PORT
from operational_interface.cat_support.supported_manufacturer import SupportedManufacturer
from operational_interface.cat_support.supported_rig import SupportedRig


class Hamlib465RigSupport(HamlibRigSupport):

    @classmethod
    def import_hamlib(cls):
        try:
            from hamlib.v4_6_5_bindings_backport.lib.python3_7.site_packages import Hamlib as Hamlib_4_6_5
        except ImportError as e:
            log_exc("Error importing Hamlib 4.6.5", e)
            raise e
        return Hamlib_4_6_5

    _rigs = {
                SupportedRig.YAESU_FTDX101D: lambda: Hamlib465RigSupport.import_hamlib().RIG_MODEL_FTDX101D,
                SupportedRig.YAESU_FTDX101MP: lambda: Hamlib465RigSupport.import_hamlib().RIG_MODEL_FTDX101MP,
                SupportedRig.ICOM_IC7760: lambda: Hamlib465RigSupport.import_hamlib().RIG_MODEL_IC7760,
                SupportedRig.ICOM_IC7610: lambda: Hamlib465RigSupport.import_hamlib().RIG_MODEL_IC7610,
    }

    @classmethod
    def supported_rigs(cls):
        return cls._rigs.keys()

    def __init__(self, rig_model, baud_rate):
        log("init %s with Hamlib 4.6.5 (LD_LIBRARY_PATH=%s)..." % (rig_model, os.environ['LD_LIBRARY_PATH']))
        hamlib_4_6_5 = self.import_hamlib()
        hamlib_4_6_5.rig_set_debug(hamlib_4_6_5.RIG_DEBUG_WARN)
        try:
            hamlib_rig_model = Hamlib465RigSupport._rigs[rig_model]()

            hamlib_rig = hamlib_4_6_5.Rig(hamlib_rig_model)
            hamlib_rig.set_conf("rig_pathname", CAT_USB_PORT)
            hamlib_rig.set_conf("serial_speed", str(baud_rate))
        except (KeyError, TypeError) as e:
            log_exc("Error initializing rig", e)
            raise e
        super().__init__(rig_model, hamlib_rig, hamlib_4_6_5.rigerror, hamlib_4_6_5.RIG_VFO_TX)
        log("init %s: done" % rig_model)

    def get_frequency(self):
        # necessary to get the frequency for the correct TX VFO, at least for RIG_MODEL_FTDX101MP
        self.hamlibRig.get_split_vfo()

        return super().get_frequency()

    def open(self):
        ret = super().open()
        # cache timeout has to be set after open because open sets it to 1000 for some reason; same with timeout
        self.hamlibRig.set_conf("cache_timeout", "10")
        self.hamlibRig.set_conf("timeout", "50")
        self.hamlibRig.set_conf("retry", "3")
        return ret
