import os

from customlogging import log, log_exc
from operational_interface.cat_support.hamlibRigSupport import HamlibRigSupport, CAT_USB_PORT
from operational_interface.cat_support.supported_rig import SupportedRig


class Hamlib40rc2RigSupport(HamlibRigSupport):

    @classmethod
    def import_hamlib(cls):
        try:
            from hamlib.v4_0_rc2.lib.python3_7.site_packages import Hamlib as Hamlib_4_0_rc2
        except ImportError as e:
            log_exc("Error importing Hamlib 4.0-rc2", e)
            raise e
        return Hamlib_4_0_rc2

    _rigs = {
        SupportedRig.YAESU_FT847: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT847,
        SupportedRig.YAESU_FT1000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1000,
        SupportedRig.YAESU_FT1000D: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1000D,
        SupportedRig.YAESU_FT1000MPMKV: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1000MPMKV,
        SupportedRig.YAESU_FT747: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT747,
        SupportedRig.YAESU_FT757: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT757,
        SupportedRig.YAESU_FT757GXII: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT757GXII,
        SupportedRig.YAESU_FT575: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT575,
        SupportedRig.YAESU_FT767: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT767,
        SupportedRig.YAESU_FT840: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT840,
        SupportedRig.YAESU_FT820: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT820,
        SupportedRig.YAESU_FT900: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT900,
        SupportedRig.YAESU_FT920: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT920,
        SupportedRig.YAESU_FT890: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT890,
        SupportedRig.YAESU_FT990: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT990,
        SupportedRig.YAESU_FT817: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT817,
        SupportedRig.YAESU_FT100: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT100,
        SupportedRig.YAESU_FT857: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT857,
        SupportedRig.YAESU_FT897: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT897,
        SupportedRig.YAESU_FT1000MP: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1000MP,
        SupportedRig.YAESU_FT1000MPMKVFLD: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1000MPMKVFLD,
        SupportedRig.YAESU_FT450: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT450,
        SupportedRig.YAESU_FT950: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT950,
        SupportedRig.YAESU_FT2000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT2000,
        SupportedRig.YAESU_FT9000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT9000,
        SupportedRig.YAESU_FT980: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT980,
        SupportedRig.YAESU_FTDX5000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FTDX5000,
        SupportedRig.YAESU_VX1700: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_VX1700,
        SupportedRig.YAESU_FT1200: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT1200,
        SupportedRig.YAESU_FT991: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT991,
        SupportedRig.YAESU_FT891: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT891,
        SupportedRig.YAESU_FTDX3000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FTDX3000,
        SupportedRig.YAESU_FT847UNI: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT847UNI,
        SupportedRig.YAESU_FT600: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT600,
        SupportedRig.YAESU_FT818: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_FT818,
        SupportedRig.KENWOOD_TS50: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS50,
        SupportedRig.KENWOOD_TS440: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS440,
        SupportedRig.KENWOOD_TS450S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS450S,
        SupportedRig.KENWOOD_TS570D: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS570D,
        SupportedRig.KENWOOD_TS690S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS690S,
        SupportedRig.KENWOOD_TS811: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS811,
        SupportedRig.KENWOOD_TS850: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS850,
        SupportedRig.KENWOOD_TS870S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS870S,
        SupportedRig.KENWOOD_TS940: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS940,
        SupportedRig.KENWOOD_TS950S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS950S,
        SupportedRig.KENWOOD_TS950SDX: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS950SDX,
        SupportedRig.KENWOOD_TS2000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS2000,
        SupportedRig.KENWOOD_TS570S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS570S,
        SupportedRig.ELECRAFT_K2: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_K2,
        SupportedRig.KENWOOD_TS930: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS930,
        SupportedRig.KENWOOD_TS680S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS680S,
        SupportedRig.KENWOOD_TS140S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS140S,
        SupportedRig.KENWOOD_TS480: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS480,
        SupportedRig.ELECRAFT_K3: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_K3,
        SupportedRig.KENWOOD_TS590S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS590S,
        SupportedRig.FLEXRADIO_F6K: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_ELAD_FDM_DUO,
        SupportedRig.KENWOOD_TS590SG: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS590SG,
        #   SupportedRig.ELECRAFT_XG3: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_XG3,
        SupportedRig.KENWOOD_TS990S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS990S,
        SupportedRig.KENWOOD_HPSDR: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_HPSDR,
        SupportedRig.KENWOOD_TS890S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TS890S,
        SupportedRig.ELECRAFT_K3S: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_K3S,
        SupportedRig.ELECRAFT_KX2: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_KX2,
        SupportedRig.ELECRAFT_KX3: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_KX3,
        SupportedRig.KENWOOD_PT8000A: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_PT8000A,
        SupportedRig.ELECRAFT_K4: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_K3,
        SupportedRig.KENWOOD_POWERSDR: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_POWERSDR,
        SupportedRig.ICOM_IC706: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC706,
        SupportedRig.ICOM_IC706MKII: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC706MKII,
        SupportedRig.ICOM_IC706MKIIG: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC706MKIIG,
        SupportedRig.ICOM_IC707: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC707,
        SupportedRig.ICOM_IC718: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC718,
        SupportedRig.ICOM_IC725: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC725,
        SupportedRig.ICOM_IC726: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC726,
        SupportedRig.ICOM_IC728: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC728,
        SupportedRig.ICOM_IC729: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC729,
        SupportedRig.ICOM_IC731: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC731,
        SupportedRig.ICOM_IC735: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC735,
        SupportedRig.ICOM_IC736: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC736,
        SupportedRig.ICOM_IC737: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC737,
        SupportedRig.ICOM_IC738: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC738,
        SupportedRig.ICOM_IC746: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC746,
        SupportedRig.ICOM_IC751: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC751,
        SupportedRig.ICOM_IC751A: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC751A,
        SupportedRig.ICOM_IC756: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC756,
        SupportedRig.ICOM_IC756PRO: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC756PRO,
        SupportedRig.ICOM_IC761: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC761,
        SupportedRig.ICOM_IC765: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC765,
        SupportedRig.ICOM_IC775: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC775,
        SupportedRig.ICOM_IC781: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC781,
        SupportedRig.ICOM_IC756PROII: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC756PROII,
        SupportedRig.ICOM_IC703: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC703,
        SupportedRig.ICOM_IC7800: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7800,
        SupportedRig.ICOM_IC756PROIII: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC756PROIII,
        SupportedRig.ICOM_IC7000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7000,
        SupportedRig.ICOM_IC7200: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7200,
        SupportedRig.ICOM_IC7700: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7700,
        SupportedRig.ICOM_IC7600: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7600,
        SupportedRig.ICOM_IC7410: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7410,
        SupportedRig.ICOM_IC9100: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC9100,
        SupportedRig.ICOM_IC7100: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7100,
        SupportedRig.ICOM_IC7300: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7300,
        SupportedRig.ICOM_IC785x: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC785x,
        SupportedRig.ICOM_IC9700: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC9700,
        SupportedRig.ICOM_IC705: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC705,
        SupportedRig.TENTEC_CI_V_OMNIVI: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_OMNIVI,
        SupportedRig.TENTEC_CI_V_OMNIVIP: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_OMNIVIP,
        SupportedRig.TENTEC_CI_V_PARAGON2: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_PARAGON2,
        SupportedRig.TENTEC_CI_V_DELTAII: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_DELTAII,
        SupportedRig.TENTEC_TT550: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT550,
        SupportedRig.TENTEC_TT538: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT538,
        SupportedRig.TENTEC_TT526: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT526,
        SupportedRig.TENTEC_TT516: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT516,
        SupportedRig.TENTEC_TT565: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT565,
        SupportedRig.TENTEC_TT585: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT585,
        SupportedRig.TENTEC_TT588: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT588,
        SupportedRig.TENTEC_TT599: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_TT599,
        SupportedRig.ALINCO_DX77: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_DX77,
        SupportedRig.ALINCO_DXSR8: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_DXSR8,
        SupportedRig.FLEXRADIO_SDR1000: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_SDR1000,
        SupportedRig.FLEXRADIO_SDR1000RFE: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_SDR1000RFE,
        SupportedRig.FLEXRADIO_DTTSP: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_DTTSP,
        SupportedRig.FLEXRADIO_DTTSP_UDP: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_DTTSP_UDP,
        SupportedRig.ADAT_ADT_200A: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_ADT_200A,
        #  SupportedRig.BARRETT_BARRETT_2050: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_BARRETT_2050,
        SupportedRig.ELAD_ELAD_FDM_DUO: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_ELAD_FDM_DUO,
        SupportedRig.MICRO_HAM: lambda: Hamlib40rc2RigSupport.import_hamlib().RIG_MODEL_IC7300
            }

    @classmethod
    def supported_rigs(cls):
        return cls._rigs.keys()

    def __init__(self, rig_model, baud_rate):
        log("init %s with Hamlib 4.0-rc2 (LD_LIBRARY_PATH=%s)..." % (rig_model, os.environ['LD_LIBRARY_PATH']))
        hamlib_4_0_rc2 = self.import_hamlib()
        hamlib_4_0_rc2.rig_set_debug(hamlib_4_0_rc2.RIG_DEBUG_WARN)
        try:
            hamlib_rig_model = Hamlib40rc2RigSupport._rigs[rig_model]()

            hamlib_rig = hamlib_4_0_rc2.Rig(hamlib_rig_model)
            hamlib_rig.set_conf("rig_pathname", CAT_USB_PORT)
            hamlib_rig.set_conf("timeout", "50")  # TODO found a timeout!!
            hamlib_rig.set_conf("cache_timeout", "10")  # cache timeout
            hamlib_rig.set_conf("retry", "3")
            hamlib_rig.set_conf("serial_speed", str(baud_rate))
        except (KeyError, TypeError) as e:
            log_exc("Error initializing rig", e)
            raise e
        super().__init__(rig_model, hamlib_rig, hamlib_4_0_rc2.rigerror, hamlib_4_0_rc2.RIG_VFO_TX)
        log("init %s: done" % rig_model)
