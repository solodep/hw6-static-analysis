# Белый список Vulture для публичного API и интерфейсных методов в src/.
# Эти символы не вызываются внутри src/, но относятся к внешнему контракту
# (используются в тестах или клиентском коде).

# Основной фасадный класс и служебный метод для тестов
Client
_.get_account_manager

# Метод интерфейса IAuthorizationSource и его реализация в ApiClient
_.ping

# Предопределённые публичные константы ответов в OperationResponse
ACCOUNT_MANAGER_RESPONSE
NO_USER_INCORRECT_PASSWORD_RESPONSE
UNDEFINED_ERROR_RESPONSE
SUCCEED_RESPONSE
NO_MONEY_RESPONSE
ENCODING_ERROR_RESPONSE
ALREADY_INITIATED_RESPONSE
NULL_ARGUMENT_EXCEPTION

_.ACCOUNT_MANAGER_RESPONSE
_.NO_USER_INCORRECT_PASSWORD_RESPONSE
_.UNDEFINED_ERROR_RESPONSE
_.SUCCEED_RESPONSE
_.NO_MONEY_RESPONSE
_.ENCODING_ERROR_RESPONSE
_.ALREADY_INITIATED_RESPONSE
_.NULL_ARGUMENT_EXCEPTION
