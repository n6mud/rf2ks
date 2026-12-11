import sys


class AppArguments:
    instance = None

    @classmethod
    def get_instance(cls):
        if cls.instance is None:
            cls.instance = AppArguments()
        return cls.instance

    def __init__(self):
        self.debugMode = False
        # We currently only test for the debug start parameter
        for arg in sys.argv:
            if arg == "-d" or arg == "-D":
                self.debugMode = True
                break
