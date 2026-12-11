import multiprocessing
import os
from abc import ABC

from operational_interface.cat_support.hamlibSupport import HamlibSupport

# use spawn to start CAT processes because other start methods cause problems (import errors, missing symbols)
multiprocessing_context = multiprocessing.get_context('spawn')


class CatBaseProcess(multiprocessing_context.Process, ABC):

    def __init__(self, rig_data, target, exchange):
        self.hamlibSupport = HamlibSupport.for_rig(rig_data["model"])
        super().__init__(name=self.__class__.__name__, target=target, args=(
            rig_data["model"],
            rig_data["baud_rate"],
            *exchange,
        ), daemon=True)

    def start(self):
        old_ld_path = os.environ.get('LD_LIBRARY_PATH')
        if old_ld_path is None:
            os.environ['LD_LIBRARY_PATH'] = self.hamlibSupport.ldPath
        else:
            os.environ['LD_LIBRARY_PATH'] += ':' + self.hamlibSupport.ldPath

        super().start()

        if old_ld_path is None:
            del os.environ['LD_LIBRARY_PATH']
        else:
            os.environ['LD_LIBRARY_PATH'] = old_ld_path
