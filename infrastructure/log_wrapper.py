import logging
import os

FORMAT = '%(asctime)s %(message)s'
DEFAULT_LEVEL = logging.DEBUG

class LogWrapper:

    PATH = './logs'

    def __init__(self, name, mode='w'):
        self.create_drectory()
        self.file_name = f'{self.PATH}/{name}.log'
        self.logger = logging.getLogger(name)
        self.logger.setLevel(DEFAULT_LEVEL)

        file_handler = logging.FileHandler(self.file_name, mode=mode)
        formatter = logging.Formatter(FORMAT, datefmt='%Y-%m-%d %H:%M:%S')

        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        self.logger.info(f'Log file created {self.file_name}')

    def create_drectory(self):
        if not os.path.exists(self.PATH):
            os.makedirs(self.PATH)