import ctypes

from customlogging import log
from operational_interface.cat_support.catBaseProcess import CatBaseProcess, multiprocessing_context
from operational_interface.cat_support.supported_rig import SupportedRig


class ThreadSafeTestResult:
    def __init__(self,
                 exchange_value=None,
                 exchange_value_success=None):
        self.exchangeValue = exchange_value or multiprocessing_context.Value(ctypes.c_float)
        self.exchangeValueSuccess = exchange_value_success or multiprocessing_context.Value(ctypes.c_bool, False)

    def get(self):
        with self.exchangeValue.get_lock(), self.exchangeValueSuccess.get_lock():
            if self.exchangeValueSuccess.value:
                return self.exchangeValue.value
            else:
                return None

    def set(self, value):
        with self.exchangeValue.get_lock(), self.exchangeValueSuccess.get_lock():
            if value is None:
                self.exchangeValueSuccess.value = False
            else:
                self.exchangeValue.value = value
                self.exchangeValueSuccess.value = True


class CatTester(CatBaseProcess):
    def __init__(self, rig_data, thread_safe_test_result: ThreadSafeTestResult):
        super().__init__(rig_data, target=self.test_frequency, exchange=(thread_safe_test_result.exchangeValue,
                                                                         thread_safe_test_result.exchangeValueSuccess,
                                                                         ))
        self.exchangeResult = thread_safe_test_result

    def test_frequency(self, rig_model: SupportedRig, baud_rate_value, exchange_value, exchange_value_success):
        rig_support = self.hamlibSupport.pythonSupport(rig_model, baud_rate_value)
        thread_safe_result = ThreadSafeTestResult(exchange_value, exchange_value_success)

        success, error = rig_support.open()
        if not success:
            log("WARNING: Error while opening device: %s" % error)
            return

        success, frequency, error = rig_support.get_frequency()
        if success:
            thread_safe_result.set(frequency)
        else:
            log("WARNING: Error while getting frequency: %s" % error)

        success, error = rig_support.close()
        if not success:
            log("WARNING: Error while closing device: %s" % error)


def test_frequency(rig_data):
    thread_safe_test_result = ThreadSafeTestResult()
    cat_tester = CatTester(rig_data, thread_safe_test_result)
    cat_tester.start()
    cat_tester.join(timeout=10)
    if cat_tester.exitcode is None:
        cat_tester.terminate()
        cat_tester.join(timeout=1)
        log("terminated " + cat_tester.name + " with exit code: " + str(cat_tester.exitcode))
    if cat_tester.exitcode is None:
        cat_tester.kill()
        cat_tester.join(timeout=1)
        log("killed " + cat_tester.name + " with exit code: " + str(cat_tester.exitcode))
    cat_tester.close()
    if thread_safe_test_result.exchangeValueSuccess:
        return thread_safe_test_result.get()
    else:
        return None
