import logging

class LogCheck:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def info_log(self, text: str)-> None:
        self.logger.info(text)

    def error_log(self, error: Exception)-> None:
        self.logger.error(f"Ошибка: {error}")
