import json
from pathlib import Path
import sys
import tempfile
import tkinter
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import Config
from data import Data


class AutoTuneTests(unittest.TestCase):
    def setUp(self):
        self.data = Data.__new__(Data)
        self.data.autoTuneSignalHandled = False
        self.data.tunerState = Data.TunerState.AUTO
        self.data.inOperate = False
        self.data.P_F = 10
        self.config = Mock()
        self.config.autoTuneAndStore.get.return_value = True
        self.interface = Mock()
        config_patch = patch('data.Config.get_instance', return_value=self.config)
        interface_patch = patch('data.InterfaceWrapper.getInstance', return_value=self.interface)
        config_patch.start()
        interface_patch.start()
        self.addCleanup(config_patch.stop)
        self.addCleanup(interface_patch.stop)

    def test_once_per_signal_including_tuning_power_drop(self):
        self.data.auto_tune_on_signal()
        self.data.auto_tune_on_signal()
        self.data.tunerState = Data.TunerState.AUTO_TUNING_FROM_AUTO
        self.data.P_F = 0
        self.data.auto_tune_on_signal()
        self.data.tunerState = Data.TunerState.AUTO
        self.data.P_F = 10
        self.data.auto_tune_on_signal()
        self.interface.autotune.assert_called_once_with()
        self.data.P_F = 0
        self.data.auto_tune_on_signal()
        self.data.P_F = 10
        self.data.auto_tune_on_signal()
        self.assertEqual(self.interface.autotune.call_count, 2)

    def test_disabled_setting(self):
        self.config.autoTuneAndStore.get.return_value = False
        self.data.auto_tune_on_signal()
        self.interface.autotune.assert_not_called()

    def test_only_auto_mode_in_standby_with_detected_tuning_power(self):
        for state in Data.TunerState:
            for operate in (True, False):
                for power in (0, 2.9, 3, 30, 30.1):
                    with self.subTest(state=state, operate=operate, power=power):
                        self.interface.reset_mock()
                        self.data.autoTuneSignalHandled = False
                        self.data.tunerState = state
                        self.data.inOperate = operate
                        self.data.P_F = power
                        self.data.auto_tune_on_signal()
                        expected = state == Data.TunerState.AUTO and not operate and 3 <= power <= 30
                        self.assertEqual(self.interface.autotune.called, expected)

    def test_fetch_dispatches_command_without_recursive_fetch(self):
        self.data.updateAll = Mock()
        watcher = Mock()
        self.data.fetchWatchers = {watcher}
        self.data.fetchEnd = Mock()
        self.data.fetch_data_once()
        self.data.updateAll.assert_called_once_with()
        self.interface.autotune.assert_called_once_with()
        watcher.assert_called_once_with()
        self.data.fetchEnd.assert_called_once_with()


class AutoTuneConfigTests(unittest.TestCase):
    def test_defaults_enabled_and_persists_disabled(self):
        interpreter = tkinter.Tcl()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config.json'
            path.write_text(json.dumps({'ftp': {}, 'customDeviceName': 'Test'}))
            with patch('jsonFileStorageABC.GUI_STATICS_FOLDER', directory), \
                    patch('tkinter._default_root', interpreter, create=True):
                config = Config()
                self.assertTrue(config.autoTuneAndStore.get())
                config.autoTuneAndStore.set(False)
                config.save_auto_tune_and_store()
                self.assertFalse(Config().autoTuneAndStore.get())


if __name__ == '__main__':
    unittest.main()
