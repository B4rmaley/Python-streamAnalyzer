class StreamStatsError(Exception):
    """Базовое исключение пакета"""


class UnsupportedFormatError(StreamStatsError):
    """Формат входного файла не поддерживается"""


class InvalidEventError(StreamStatsError):
    """Событие не прошло валидацию обязательных полей"""


class InvalidTimestampError(InvalidEventError):
    """Временная метка не является корректным ISO 8601"""


class CliConfigError(StreamStatsError):
    """Ошибка конфигурации командной строки"""