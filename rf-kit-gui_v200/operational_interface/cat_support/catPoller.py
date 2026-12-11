import ctypes
import time

from customlogging import log
from operational_interface.cat_support.catBaseProcess import CatBaseProcess, multiprocessing_context
from operational_interface.cat_support.hamlibRigSupport import HamlibRigSupport
from operational_interface.cat_support.supported_rig import SupportedRig

POLLING_INTERVAL_SECONDS = 0.06
SLEEP_SECONDS = 0.01


class ThreadSafeValue:
    def __init__(self,
                 exchange_value=None,
                 exchange_value_timestamp=None):
        self.exchangeValue = exchange_value or multiprocessing_context.Value(ctypes.c_float)
        self.exchangeValueTimestamp = exchange_value_timestamp or multiprocessing_context.Value(ctypes.c_int64,
                                                                                                0)  # very old timestamp, thus value seen invalid

    def get(self, max_value_age_in_seconds):
        with self.exchangeValue.get_lock(), self.exchangeValueTimestamp.get_lock():
            if time.time_ns() - self.exchangeValueTimestamp.value <= max_value_age_in_seconds * 1000000000:
                return self.exchangeValue.value
            else:
                return None

    def set(self, value):
        with self.exchangeValue.get_lock(), self.exchangeValueTimestamp.get_lock():
            if value is None:
                self.exchangeValueTimestamp.value = 0  # very old timestamp, thus value seen invalid
            else:
                self.exchangeValue.value = value
                self.exchangeValueTimestamp.value = time.time_ns()


class CatPoller(CatBaseProcess):

    def __init__(self, rig_data, thread_safe_value: ThreadSafeValue):
        exchange_do_stop = multiprocessing_context.Value(ctypes.c_bool, False)
        super().__init__(rig_data, target=self.poll_frequency,
                         exchange=(thread_safe_value.exchangeValue,
                                   thread_safe_value.exchangeValueTimestamp,
                                   exchange_do_stop))
        self.do_stop = exchange_do_stop

    def stop(self):
        self.do_stop.value = True
        while self.is_alive():
            time.sleep(SLEEP_SECONDS)

    def poll_frequency(self, rig_model: SupportedRig, baud_rate_value, exchange_value, exchange_value_timestamp,
                       exchange_do_stop):
        rig_support = self.hamlibSupport.pythonSupport(rig_model, baud_rate_value)
        thread_safe_value = ThreadSafeValue(exchange_value, exchange_value_timestamp)

        open_retrying(rig_support, exchange_do_stop)

        while not exchange_do_stop.value:
            success, frequency, error = rig_support.get_frequency()
            if not success:
                log("WARNING: Error while getting frequency: %s" % error)
                reopen_retrying(rig_support, exchange_do_stop)
            elif frequency == 0:
                log("discarded CAT frequency of 0")
            elif not exchange_do_stop.value:
                thread_safe_value.set(frequency)

            stoppable_sleep(POLLING_INTERVAL_SECONDS, SLEEP_SECONDS, exchange_do_stop)

        success, error = rig_support.close()
        if not success:
            log("WARNING: Error while closing device: %s" % error)


def reopen_retrying(rig_support: HamlibRigSupport, exchange_do_stop):
    close_success, close_error = rig_support.close()
    if not close_success:
        log("WARNING: Error while closing device: %s" % close_error)
    open_retrying(rig_support, exchange_do_stop)


def open_retrying(rig_support: HamlibRigSupport, exchange_do_stop):
    while not exchange_do_stop.value:
        success, error = rig_support.open()
        if not success:
            log("WARNING: Error while opening device: %s" % error)
            stoppable_sleep(POLLING_INTERVAL_SECONDS, SLEEP_SECONDS, exchange_do_stop)
        else:
            break


def stoppable_sleep(total_time, interval, exchange_stop):
    sleep_time = 0
    while sleep_time < total_time and not exchange_stop.value:
        time.sleep(interval)
        sleep_time += interval


