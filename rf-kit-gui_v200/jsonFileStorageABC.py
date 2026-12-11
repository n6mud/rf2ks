import json
import os
from abc import ABC, abstractmethod

GUI_STATICS_FOLDER = '/home/pi/rf-kit-statics'


class JsonFileStorageABC(ABC):
    def __init__(self, json_file_name):
        self.jsonFilePath = GUI_STATICS_FOLDER + '/' + json_file_name

    def load(self, key):
        config_json_data = self.load_config_json_from_file()
        return config_json_data[key]

    def load_with_default(self, key, default_value):
        config_json_data = self.load_config_json_from_file()
        value = config_json_data.get(key)
        if value is None:
            self.save(key, default_value)
            return default_value
        else:
            return value

    def save(self, key, value):
        config_json_data = self.load_config_json_from_file()
        config_json_data[key] = value
        self.write_config_json_to_file(config_json_data)

    def remove(self, key):
        self.remove_after_value_callback(key, lambda v: None)

    def remove_after_value_callback(self, key, value_callback):
        config_json_data = self.load_config_json_from_file()
        value = config_json_data.pop(key, None)
        value_callback(value)
        self.write_config_json_to_file(config_json_data)

    def load_config_json_from_file(self):
        with open(self.jsonFilePath) as config_file:
            config_json_data = json.load(config_file)
        return config_json_data

    def load_config_json_from_file(self):
        try:
            with open(self.jsonFilePath) as config_file:
                return json.load(config_file)
        except FileNotFoundError:
            self.init_json_file()
            return self.load_config_json_from_file()

    @abstractmethod
    def init_json_file(self):
        """
        init the JSON file
        """
        pass

    def write_config_json_to_file(self, config_json_data):
        with open(self.jsonFilePath, "w") as config_file:
            json.dump(config_json_data, config_file, indent=2)
        if os.name == 'posix':
            os.system('sync')
