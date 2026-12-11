import multiprocessing
import threading
import traceback
from datetime import datetime


def log(msg):
    process = multiprocessing.current_process()
    thread = threading.current_thread()
    print(str(datetime.now()) + " --- [" + process.name + ", " + str(thread.getName()) + "] --- " + str(msg), flush=True)


def log_exc(msg, excvalue: Exception, exctype=None, tb=None):
    exctype = exctype or type(excvalue)
    tb = tb or excvalue.__traceback__

    formatted_exception_lines = traceback.format_exception(exctype, excvalue, tb)
    process = multiprocessing.current_process()
    thread = threading.current_thread()
    print(str(datetime.now()) + " --- [" + process.name + ", " + str(thread.getName()) + "] --- " + str(msg))
    print(*formatted_exception_lines, sep='\n', flush=True)
