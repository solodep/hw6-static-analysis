# Отчёт по домашнему заданию 6: Статический анализ и CI

- Репозиторий: https://github.com/solodep/hw6-static-analysis
- Workflow CI: `.github/workflows/static-analysis.yml`
- Фактическая часть отчёта формируется автоматически при успешном прогоне GitHub Actions, публикуется в Summary запуска и загружается как artifact `static-analysis-report` (`static-analysis-report.md`).

## 1. Используемые инструменты и порядок проверок

Цепочка запускается последовательно в следующем порядке:

1. `black --check --diff .` (black 26.12.0)
2. `flake8 --extend-ignore=CCR001 src` (flake8 7.5.0)
3. `flake8 --select=CCR001 --max-cognitive-complexity=7 src` (flake8-cognitive-complexity 0.1.0)
4. `pyrefly check --config pyrefly.toml` (pyrefly 1.5.3)
5. `vulture src vulture_whitelist.py` (vulture 2.16)
6. `bandit -r src` (bandit 1.9.4)
7. `pytest -v` (pytest 8.1.1)

Во всех шагах не используются директивы подавления `# noqa`, `# type: ignore`, `# nosec`, а также заглушки `|| true` и `continue-on-error: true`. Исходный файл `pyrefly.toml` сохранён без изменений.

---

## 2. Разбор ошибок по этапам (до и после исправления)

### 2.1. `black` (форматирование кода)

**Сокращённый вывод до исправления** (`black --check --diff src`):

```text
would reformat src/ru/hse/Account.py
would reformat src/ru/hse/IAuthorizationSource.py
would reformat src/ru/hse/IAccountDataSource.py
would reformat src/ru/hse/OperationException.py
would reformat src/ru/hse/client/Client.py
would reformat src/ru/hse/client/ApiClient.py
error: cannot format src/ru/hse/client/AccountManager.py
would reformat src/ru/hse/OperationResponse.py
Oh no!
7 files would be reformatted, 3 files would be left unchanged, 1 file would fail to reformat.
```

Команда `black --check tests` отдельно показала, что все 5 файлов тестов требовали форматирования (`5 files would be reformatted`).

**Причина и исправление:**
- Главной проблемой стала синтаксическая ошибка в `src/ru/hse/client/AccountManager.py`: объявление `def call_register(...)` на строке 97 находилось без отступа на уровне модуля, а следующий метод `def call_login(...)` на строке 117 имел отступ 4 пробела. Из-за этого парсер выдавал `IndentationError`, что блокировало и `black`, и все последующие анализаторы.
- В остальных файлах отсутствовал перенос строки в конце файла, использовались одинарные кавычки вперемешку с двойными, отсутствовали висячие запятые в многострочных списках, а также встречались слишком длинные строки и лишние пустые строки.
- Отступ `call_register` исправлен, после чего код в `src/`, `tests/` и `vulture_whitelist.py` отформатирован командой `black .`. В CI проверка запускается на всём репозитории (`black --check --diff .`).

**Вывод после исправления** (`black --check --diff .`):

```text
All done!
18 files would be left unchanged.
```
Код возврата: `0`.

---

### 2.2. `flake8` (стиль и базовые ошибки)

**Выдержка из вывода до исправления** (`flake8 --extend-ignore=CCR001 src`, исходный код):

```text
src/ru/hse/Account.py:1:1: F401 'string' imported but unused
src/ru/hse/Account.py:15:13: F821 undefined name 'random'
src/ru/hse/Account.py:31:80: E501 line too long (81 > 79 characters)
... (ещё 8 предупреждений E501 и W292 в Account.py)
src/ru/hse/IAccountDataSource.py:8:80: E501 line too long (86 > 79 characters)
src/ru/hse/IAccountDataSource.py:12:80: E501 line too long (85 > 79 characters)
src/ru/hse/IAccountDataSource.py:17:13: W292 no newline at end of file
src/ru/hse/IAuthorizationSource.py:21:13: W292 no newline at end of file
src/ru/hse/OperationException.py:9:34: W292 no newline at end of file
src/ru/hse/OperationResponse.py:3:1: F401 'typing.Optional' imported but unused
src/ru/hse/OperationResponse.py:3:1: F401 'typing.Union' imported but unused
src/ru/hse/OperationResponse.py:5:1: F401 'javaobj' imported but unused
src/ru/hse/OperationResponse.py:9:1: F401 'javaobj.v2.transformers.JavaInt' imported but unused
src/ru/hse/OperationResponse.py:69:82: E203 whitespace before ':'
src/ru/hse/OperationResponse.py:130:1: E305 expected 2 blank lines after class or function definition, found 1
... (ещё 14 предупреждений E501 и W292 в OperationResponse.py)
src/ru/hse/client/AccountManager.py:117:75: E999 IndentationError: unindent does not match any outer indentation level
src/ru/hse/client/ApiClient.py:1:1: F401 'contextlib.closing' imported but unused
src/ru/hse/client/ApiClient.py:2:1: F401 'urllib.parse.urlencode' imported but unused
src/ru/hse/client/ApiClient.py:31:16: F821 undefined name 'timeout'
src/ru/hse/client/ApiClient.py:41:5: E303 too many blank lines (2)
src/ru/hse/client/ApiClient.py:95:1: W293 blank line contains whitespace
... (ещё 8 предупреждений E501 и W292 в ApiClient.py и 2 в Client.py)
```

Всего 56 замечаний. После исправления `IndentationError` в `AccountManager.py` открылись ещё 29 замечаний внутри этого файла:

```text
src/ru/hse/client/AccountManager.py:1:1: F401 'atexit' imported but unused
src/ru/hse/client/AccountManager.py:2:1: F401 'threading' imported but unused
src/ru/hse/client/AccountManager.py:4:1: F401 'collections' imported but unused
src/ru/hse/client/AccountManager.py:5:1: F401 'typing.Dict' imported but unused
src/ru/hse/client/AccountManager.py:14:1: F811 redefinition of unused 'Lock' from line 3
src/ru/hse/client/AccountManager.py:88:59: E225 missing whitespace around operator
... (23 предупреждения E501)
```

**Исправления в коде:**
- Удалены все неиспользуемые импорты (`F401`) и повторный импорт `Lock` (`F811` в `AccountManager.py`).
- `Account.py:15` (`F821 undefined name 'random'`): `random` использовался только для заполнения неиспользуемого поля `self._private_key` (см. подробный разбор в пунктах 2.4–2.6). Блок удалён.
- `ApiClient.py:31` (`F821 undefined name 'timeout'`): блок `if timeout == -999: import time; time.sleep("5")` представлял собой нерабочий отладочный фрагмент с двумя ошибками (необъявленная переменная и строка вместо числа в `time.sleep`). Блок удалён.
- Замечания по отступам, пустым строкам, пробелам вокруг операторов и переносам в конце файлов (`E225`, `E303`, `E305`, `W292`, `W293`) исправлены в ходе правок и прогона `black`.

**Обоснование конфигурации `.flake8`:**

```ini
[flake8]
max-line-length = 88
extend-ignore = E203
```

По умолчанию `black` форматирует строки до 88 символов, а `flake8` ограничивает длину 79 символами (`E501`). Без `max-line-length = 88` эти два инструмента конфликтуют на строках длиной 80–88 символов (например, сигнатура `IAccountDataSource.withdraw` имеет длину 86 символов). Правило `E203` (пробел перед `:` в срезах) также известно как несовместимое с `black` и рекомендовано к исключению в официальной документации `black`. Правило `CCR001` в `.flake8` не отключалось: оно игнорируется только флагом `--extend-ignore=CCR001` на втором шаге и проверяется на третьем.

**Вывод после исправления** (`flake8 --extend-ignore=CCR001 src`):

```text
(вывод пуст, замечаний не обнаружено)
```
Код возврата: `0`.

---

### 2.3. `flake8-cognitive-complexity` (когнитивная сложность)

**Вывод до исправления** (`flake8 --select=CCR001 --max-cognitive-complexity=7 src`):

```text
src/ru/hse/Account.py:25:5: CCR001 Cognitive complexity is too high (11 > 7)
src/ru/hse/Account.py:49:5: CCR001 Cognitive complexity is too high (8 > 7)
src/ru/hse/Account.py:69:5: CCR001 Cognitive complexity is too high (9 > 7)
src/ru/hse/OperationResponse.py:56:5: CCR001 Cognitive complexity is too high (8 > 7)
```

**Проведённый рефакторинг:**
1. **`Account.withdraw` (11), `Account.deposit` (8), `Account.get_balance` (9):**
   Все три метода дублировали длинную цепочку `if/elif` с вложенными проверками `isinstance(response.body, float)`. Общая логика разбора ответа вынесена в статический метод `_handle_operation_response(response, simple_responses, float_body_codes)`:
   - простые коды (`CONNECTION_ERROR`, `NOT_LOGGED`, `INCORRECT_SESSION`) возвращаются из переданного словаря `simple_responses`;
   - `UNDEFINED_ERROR` возвращается без изменений;
   - коды с числовым телом (`SUCCEED`, а для `withdraw` также `NO_MONEY`) проверяются на `isinstance(response.body, float)`;
   - всё остальное заворачивается в `OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)`.
   В результате сложность `withdraw`, `deposit` и `get_balance` снизилась до 2, сложность `_handle_operation_response` равна 4, а поведение на всех кодах ответа полностью сохранено (в частности, `deposit` по-прежнему не обрабатывает `INCORRECT_SESSION` и `NO_MONEY`).
2. **`OperationResponse.from_string` (8):**
   Цепочка `find("|")` и вложенные `if/elif` по `mode == 1/2/3` заменены на разбиение `raw_response.split("|", 2)` и отдельный вспомогательный метод `_parse_body_by_mode(cls, mode, payload)`. Заодно убрана мёртвая ветка `elif False: return 42` и конструкция `except: pass` (возврат `UNDEFINED_ERROR` перенесён прямо в `except`). Сложность `from_string` снизилась до 5, сложность `_parse_body_by_mode` равна 3.
3. **`AccountManager.register`, `login`, `logout`:**
   После добавления проверок `hashed is None` (для `pyrefly`) повторяющаяся обработка неуспешных ответов вынесена в метод `_record_error_response(response, passthrough_codes)`, чтобы сложность методов оставалась ниже порога 7.

**Вывод после исправления** (`flake8 --select=CCR001 --max-cognitive-complexity=7 src`):

```text
(вывод пуст, замечаний не обнаружено)
```
Код возврата: `0`.

---

### 2.4. `pyrefly` (статическая типизация)

Конфигурация `pyrefly.toml` использована в исходном виде без правок. До починки `IndentationError` в `AccountManager.py` анализатор выдавал 39 ошибок (из-за каскадных ошибок парсинга и «пропавших» методов класса). После исправления отступа на строке 97 осталось 18 реальных ошибок и 1 предупреждение.

**Вывод до исправления** (`pyrefly check --config pyrefly.toml`, после починки отступа `call_register`):

```text
ERROR Could not find name `random` [unknown-name] (src/ru/hse/Account.py:15:13)
ERROR Cannot set item in `list[None]` [unsupported-operation] (src/ru/hse/Account.py:17:13)
ERROR Expected a callable, got `str` [not-callable] (src/ru/hse/OperationResponse.py:103:20)
ERROR Instance method `helper_function` must accept the instance as its first positional parameter [bad-function-definition] (src/ru/hse/OperationResponse.py:114:9)
ERROR Argument `str | None` is not assignable to parameter `password` with type `str` in function `AccountManager.call_register` [bad-argument-type] (src/ru/hse/client/AccountManager.py:52:50)
ERROR Expected 1 positional argument, got 2 in function `OperationException.__init__` [bad-argument-count] (src/ru/hse/client/AccountManager.py:65:106)
ERROR Argument `str | None` is not assignable to parameter `password` with type `str` in function `AccountManager.call_login` [bad-argument-type] (src/ru/hse/client/AccountManager.py:80:47)
ERROR Expected 1 positional argument, got 2 in function `OperationException.__init__` [bad-argument-count] (src/ru/hse/client/AccountManager.py:94:106)
ERROR Argument `Unknown | None` is not assignable to parameter `active_session` with type `int` in function `IAuthorizationSource.logout` [bad-argument-type] (src/ru/hse/client/AccountManager.py:142:70)
ERROR Missing argument `resp` in function `OperationException.__init__` [missing-argument] (src/ru/hse/client/AccountManager.py:174:63)
ERROR Unexpected keyword argument `code` in function `OperationException.__init__` [unexpected-keyword] (src/ru/hse/client/AccountManager.py:174:64)
ERROR Unexpected keyword argument `body` in function `OperationException.__init__` [unexpected-keyword] (src/ru/hse/client/AccountManager.py:174:107)
WARN Cannot find type stubs for module `requests` [untyped-import] (src/ru/hse/client/ApiClient.py:5:8)
ERROR Could not find name `timeout` [unknown-name] (src/ru/hse/client/ApiClient.py:31:16)
ERROR Argument `Literal['5']` is not assignable to parameter `seconds` with type `SupportsIndex | float` in function `time.sleep` [bad-argument-type] (src/ru/hse/client/ApiClient.py:33:28)
ERROR Class member `ApiClient.deposit` overrides parent class `IAccountDataSource` in an inconsistent manner [bad-override-param-name] (src/ru/hse/client/ApiClient.py:41:9)
ERROR Cannot index into `Collection[OperationException]` [bad-index] (src/ru/hse/client/Client.py:23:19)
ERROR Cannot index into `Collection[OperationException]` [bad-index] (src/ru/hse/client/Client.py:40:19)
ERROR Cannot index into `Collection[OperationException]` [bad-index] (src/ru/hse/client/Client.py:58:19)
INFO 18 errors (1 warning)
```

**Разбор и исправления (без единого `# type: ignore`):**
- `Account.py`: удалён неиспользуемый и сломанный блок инициализации `self._private_key` (снимает `unknown-name` и `unsupported-operation` на `list[None]`). Добавлены аннотации `self.login: str`, `self.storage: Optional[IAccountDataSource]`, `self.active_session: Optional[int]` и сигнатуры методов.
- `OperationResponse.py`:
  - в `__str__` исправлен реальный баг `return sb()` (попытка вызвать строку как функцию заменена на `return sb`);
  - удалён мёртвый метод `helper_function()` без `self`;
  - предопределённые экземпляры класса аннотированы как `ClassVar["OperationResponse"]` (вместо начального `= None`), благодаря чему `pyrefly` корректно выводит их тип как `OperationResponse`, а не `OperationResponse | None`.
- `AccountManager.py`:
  - в `register` и `login` добавлена проверка `if hashed is None:` с регистрацией `OperationResponse.ENCODING_ERROR`, что сужает тип `hashed` с `Optional[str]` до `str` перед передачей в `call_register`/`call_login`;
  - в `register` (строка 65), `login` (строка 94) и `logout` (строка 174) исправлены реальные ошибки конструирования исключения: вместо `OperationException(OperationResponse.INCORRECT_RESPONSE, response)` и `OperationException(code=..., body=...)` теперь передаётся один объект `OperationResponse(code=OperationResponse.INCORRECT_RESPONSE, body=response)`;
  - в `call_logout` результат `account.get_active_session()` сохраняется в переменную `active_session` и проверяется на `is None`, после чего тип гарантированно сужается до `int`;
  - возвращаемый тип `get_exceptions()` изменён с `Collection[OperationException]` на `list[OperationException]` (метод фактически и возвращает `list(self.exceptions_list)`), что устранило все 3 ошибки `bad-index` в `Client.py` при взятии среза `[size:]`.
- `ApiClient.py`:
  - удалён сломанный фрагмент с `timeout == -999` и `time.sleep("5")`;
  - в `deposit` параметр `amount` переименован в `balance`, чтобы сигнатура совпадала с абстрактным методом `IAccountDataSource.deposit(self, login: str, session: int, balance: float) -> OperationResponse`;
  - добавлены аннотации типов в `get_balance`, `logout` и `__init__`;
  - для устранения предупреждения `untyped-import` по `requests` установлен пакет `types-requests` (в том числе в CI).

**Вывод после исправления** (`pyrefly check --config pyrefly.toml`):

```text
INFO Checking project configured at `.../pyrefly.toml`
INFO 0 errors
```
Код возврата: `0`.

---

### 2.5. `vulture` (поиск мёртвого кода в `src/`)

**Выдержка из вывода до исправления** (`vulture src`, после починки отступа `AccountManager.py`):

```text
src/ru/hse/Account.py:60: unreachable code after 'return' (100% confidence)
src/ru/hse/client/AccountManager.py:1: unused import 'atexit' (90% confidence)
src/ru/hse/client/AccountManager.py:5: unused import 'Dict' (90% confidence)
src/ru/hse/client/ApiClient.py:1: unused import 'closing' (90% confidence)
src/ru/hse/client/ApiClient.py:2: unused import 'urlencode' (90% confidence)
src/ru/hse/client/ApiClient.py:93: unused method 'ping_server' (60% confidence)
src/ru/hse/client/ApiClient.py:96: unused method 'ping' (60% confidence)
src/ru/hse/client/ApiClient.py:96: unused variable 'retry_count' (100% confidence)
src/ru/hse/client/Client.py:7: unused class 'Client' (60% confidence)
src/ru/hse/client/Client.py:16: unused method 'get_account_manager' (60% confidence)
src/ru/hse/IAuthorizationSource.py:19: unused method 'ping' (60% confidence)
src/ru/hse/IAuthorizationSource.py:20: unused variable 'retry_count' (100% confidence)
src/ru/hse/OperationResponse.py:3: unused import 'Union' (90% confidence)
src/ru/hse/OperationResponse.py:5: unused import 'javaobj' (90% confidence)
src/ru/hse/OperationResponse.py:9: unused import 'JavaInt' (90% confidence)
src/ru/hse/OperationResponse.py:28..37: unused variable 'ACCOUNT_MANAGER_RESPONSE', ... (8 шт., 60%)
src/ru/hse/OperationResponse.py:70: unsatisfiable 'if' condition (100% confidence)
src/ru/hse/OperationResponse.py:114: unused function 'helper_function' (60% confidence)
src/ru/hse/OperationResponse.py:117: unreachable code after 'return' (100% confidence)
src/ru/hse/OperationResponse.py:130..139: unused attribute 'ACCOUNT_MANAGER_RESPONSE', ... (8 шт., 60%)
```

**Классификация и принятые меры:**

1. **Реальный мёртвый код (удалён):**
   - `Account.py:60` — недостижимый `return 42` после `return OperationResponse.NOT_LOGGED_RESPONSE`;
   - `OperationResponse.py:70` — невыполнимая ветка `elif False: return 42`;
   - `OperationResponse.py:114, 117` — неиспользуемая функция `helper_function()` и недостижимый `print(...)` после `return`;
   - `ApiClient.py:93` — неиспользуемый метод `ping_server` (отсутствует в `IAuthorizationSource`, нигде не вызывается, использует неверный флаг `ping -1` и `shell=True`);
   - все неиспользуемые импорты (`string`, `atexit`, `threading`, `collections`, `Dict`, `closing`, `urlencode`, `Union`, `javaobj`, `JavaInt`);
   - поле `self._private_key` в `Account.__init__`: нигде в проекте не читается (Vulture не отмечал его только из-за чтения `len(self._private_key)` в том же цикле заполнения).
2. **Устранено правкой кода:**
   - `Optional` в `Account.py`: на первом прогоне Vulture помечал импорт неиспользуемым, так как аннотация была в строковых кавычках `"Optional[IAccountDataSource]"`. Кавычки убраны;
   - `retry_count` в `IAuthorizationSource.ping` и `ApiClient.ping`: параметр реально используется в цикле повторных попыток подключения в `ApiClient.ping`.
3. **Ложные срабатывания / внешний API (вынесены в `vulture_whitelist.py`):**
   - `Client` — основной фасадный класс, точка входа для внешнего клиентского кода и тестов; внутри `src/` его никто не импортирует.
   - `Client.get_account_manager` — служебный метод для тестов (прямо указано в комментарии в `Client.py:15`).
   - `ping` (`IAuthorizationSource.ping` и `ApiClient.ping`) — метод публичного интерфейса источника авторизации, реализованный в `ApiClient`.
   - 8 предопределённых констант `OperationResponse` (`ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE`, `ALREADY_INITIATED_RESPONSE`, `NULL_ARGUMENT_EXCEPTION`) — часть публичного набора статических ответов класса наравне с используемыми `NOT_LOGGED_RESPONSE`, `INCORRECT_SESSION_RESPONSE` и `CONNECTION_ERROR_RESPONSE`. Их удаление нарушило бы совместимость API.

**Вывод после исправления** (`vulture src vulture_whitelist.py`):

```text
(вывод пуст, замечаний не обнаружено)
```
Код возврата: `0`.

---

### 2.6. `bandit` (поиск уязвимостей в `src/`)

Проверка выполняется без фильтрации по уровню (`bandit -r src`, учитываются Low, Medium и High).

**Сводка срабатываний до исправления** (`bandit -r src`, после починки отступа `AccountManager.py`):

```text
>> [B311:blacklist] Low/High   src/ru/hse/Account.py:15             random.Random(hash(login))
>> [B403:blacklist] Low/High   src/ru/hse/OperationResponse.py:2    import pickle
>> [B107:hardcoded_password_default] Low/Medium src/ru/hse/client/AccountManager.py:29  password: str = ""
>> [B101:assert_used] Low/High src/ru/hse/client/AccountManager.py:98, 118, 139         assert self.server_auth_data is not None (3 шт.)
>> [B404:blacklist] Low/High   src/ru/hse/client/ApiClient.py:4     import subprocess
>> [B113:request_without_timeout] Medium/Low src/ru/hse/client/ApiClient.py:25, 49, 69, 81, 105, 125  requests.post(...) (6 шт.)
>> [B501:request_with_no_cert_validation] High/High src/ru/hse/client/ApiClient.py:53    verify=False
>> [B602:subprocess_popen_with_shell_equals_true] High/High src/ru/hse/client/ApiClient.py:94, 97  subprocess.Popen(..., shell=True) (2 шт.)

Total issues (by severity): Low: 7, Medium: 6, High: 3 (итого 16)
```

**Разбор и исправления (без `# nosec` и без отключения правил):**

| Код | Уровень | Место | Суть проблемы | Исправление |
| --- | --- | --- | --- | --- |
| `B602`, `B404` | High, Low | `ApiClient.py:4, 94, 97` | Command injection (CWE-78): подстановка `host` в строку команды `subprocess.Popen(..., shell=True)` | Мёртвый метод `ping_server` удалён. `ping` переписан без `subprocess` через `socket.create_connection` с разбором хоста/порта через `urlparse`, использованием `retry_count` и `self.timeout`. Заодно решена проблема несовместимости флага `ping -c` под Windows |
| `B501` | High | `ApiClient.py:53` | Отключение проверки SSL-сертификатов (`verify=False`, CWE-295) | Аргумент `verify=False` удалён, используется проверка сертификатов по умолчанию |
| `B113` | Medium | `ApiClient.py` (6 мест) | HTTP-запросы `requests.post` без таймаута (риск зависания, CWE-400) | Все 6 запросов сведены к общему методу `_post` с параметром `timeout=self.timeout` (`DEFAULT_TIMEOUT = 10.0`) |
| `B311` | Low | `Account.py:15` | Некриптографический ГПСЧ `random` с предсказуемым seed `hash(login)` для `_private_key` (CWE-330) | Поле `_private_key` не используется в проекте и удалено (при реальной генерации ключей следует использовать `secrets`) |
| `B403` | Low | `OperationResponse.py:2, 109` | Импорт и использование `pickle` (риски десериализации, CWE-502) | `pickle.dumps` в `_response_to_string` заменён на безопасную сериализацию `json.dumps(obj).encode("utf-8")` (десериализация ответов сервера идёт через `javaobj`, `pickle.loads` нигде не применяется) |
| `B107` | Low | `AccountManager.py:29` | Дефолтное значение `password: str = ""` в `get_encoded_password` | Значение по умолчанию заменено на `Optional[str] = None`; поведение для `None` и `""` не изменилось |
| `B101` | Low | `AccountManager.py:98, 118, 139` | `assert` в рабочем коде отключается при запуске `python -O` (CWE-703) | Заменены на метод `_require_auth_source()`, который явно выбрасывает `OperationException(OperationResponse(code=OperationResponse.NULL_ARGUMENT))` |

У `ping` со схемой и без явного порта раньше мог использоваться порт базового адреса клиента. Теперь при передаче полного URL `ping` использует его порт или стандартный порт схемы (80 для HTTP, 443 для HTTPS). Для имени хоста без порта используются настройки базового адреса. Проверка с подменой сокета выявила три ошибки выбора порта. После правки прошли все шесть сценариев.

**Вывод после исправления** (`bandit -r src`):

```text
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 658
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```
Код возврата: `0`.

---

## 3. Дополнительный анализ `tests/` (`vulture` и `bandit`)

### 3.1. Анализ `tests/` с помощью `vulture tests`

В исходных тестах было **117** срабатываний, в текущих осталось **116** (все с уверенностью 60%).

| Категория | Находка | Кол-во | Тип | Пояснение |
| --- | --- | :---: | --- | --- |
| Моки | `unused attribute 'return_value'` | 78 | Ложное срабатывание | Атрибут `unittest.mock.Mock` (`create_autospec`) задаёт возвращаемое значение мока и читается внутри библиотеки `unittest.mock`, а не в коде тестов |
| Моки | `unused attribute 'side_effect'` | 5 | Ложное срабатывание | Аналогично: конфигурация последовательности ответов мока, используется внутри `unittest.mock` |
| Фикстуры | `unused method 'server_for_tests'` (`TestServerClientSystem.py:24`) | 1 | Ложное срабатывание | Фикстура с декоратором `@pytest.fixture(scope="module", autouse=True)` вызывается фреймворком `pytest` неявно |
| Локальные переменные | `unused variable 'encoded_password'` | 28 | Реальный мёртвый код | Переменная вычисляется в секции `# arrange` (`AccountManager.get_encoded_password(...)`), но дальше в тесте не используется. Это артефакт переноса тестов с Java (где закодированный пароль передавался в `expect(...)` у EasyMock) |
| Локальные переменные | `unused variable 'encodedIncorrect'` (`TestServerlessAccountManagerAuth.py:48, 96, 131`) | 3 | Реальный мёртвый код | Тот же артефакт переноса с Java: переменная объявляется и не читается |
| Локальные переменные | `unused variable 'manager'` (`TestServerlessAccountManagerAuth.py:282`) | 1 | Реальный мёртвый код | `manager = None` в `test_account_manager_init_null_argument_first` не используется |

Срабатывание `unused attribute 'activeSession'` было реальным. В `test_client_logout_not_logged_local` атрибут `a.activeSession` исправлен на `a.active_session`. Тест и раньше проходил, потому что `AccountManager.logout` сначала проверяет наличие логина в `self.active_accounts`. Теперь в тесте значение сессии записывается в нужное поле.

В текущей версии `vulture tests` показывает **84 ложных срабатывания** по мокам и фикстуре и **32 неиспользуемые локальные переменные**.

### 3.2. Анализ `tests/` с помощью `bandit -r tests`

Всего обнаружено **183** замечания, все имеют уровень **Low** (Medium: 0, High: 0). Одно срабатывание `B101` добавилось после появления теста на выбор порта в `ping`.

| Код Bandit | Кол-во | Примеры расположения | Оценка и пояснение |
| --- | :---: | --- | --- |
| `B101: assert_used` | 143 | Все 6 файлов в `tests/` | **Ложное срабатывание для тестов.** Оператор `assert` является основным способом проверки условий в `pytest` (с переписыванием AST), тесты не запускаются с ключом `-O` |
| `B105: hardcoded_password_string` | 33 | `TestServerlessAccountManagerAuth.py:20, 47`, `TestServerlessClientIntegrationAuth.py`, `TestServerlessClientIntegrationData.py` | **Ложное срабатывание для тестов.** Это фиктивные тестовые значения (`"somePassword"`, `"wrongPassword"`), а не реальные учётные данные |
| `B311: blacklist` | 2 | `TestServerClientSystem.py:72, 86` (`randint(0, 2000)`) | **Ложное срабатывание.** `randint` нужен лишь для генерации уникального суффикса тестового логина (`loginRegisterCorrect_<n>`), криптостойкость здесь не требуется |
| `B110: try_except_pass` | 2 | `TestServerClientSystem.py:52, 64` | **Приемлемо в контексте cleanup.** Подавление ошибок при отправке `"stop\n"` и `process.kill()` в teardown фикстуры `server_for_tests`, когда процесс Java-сервера уже мог завершиться (для большей аккуратности можно было бы сузить до `OSError`) |
| `B404`, `B603`, `B607` | 1 + 1 + 1 | `TestServerClientSystem.py:5, 35` (`Popen(["java", "-jar", jar_path.name], ...)`) | **Ложные срабатывания для тестового окружения.** Вызов идёт без `shell=True` со статическим списком аргументов и без пользовательского ввода (`B603`). Частичный путь `"java"` (`B607`) нужен, чтобы тест работал с установленной JDK в `PATH` на разных ОС и в CI |

---

## 4. Тестирование (`pytest`) и настройка GitHub Actions

### 4.1. Исправление проблем, выявленных при запуске тестов и CI

- До правок `pytest` завершался с `4 errors during collection` из-за `IndentationError` в `AccountManager.py`. После починки отступа падали 60 из 71 теста с `NameError: name 'random' is not defined` в `Account.__init__`.
- При первом запуске в чистом окружении GitHub Actions были выявлены ещё две проблемы, не проявлявшиеся при повторных локальных запусках:
  1. **Гонка инициализации маршрутов в `HomeTask04Java.jar`:** `ApiServer` сначала открывает TCP-порт (`Javalin.start(7000)`), и только потом регистрирует маршруты (`/register`, `/login` и т. д.) и выводит `Server is running on http://localhost:7000`. В фикстуре `TestServerClientSystem.py` функция `_wait_port` ориентировалась только на открытый порт, из-за чего на CI-раннере запросы на `/register` уходили раньше регистрации роута и получали `404`. В workflow сервер запускается до `pytest` с ожиданием строки `Server is running on http://localhost:7000` в логе и передачей `SERVER_URL=http://localhost:7000` (механизм внешнего сервера уже предусмотрен в `TestServerClientSystem.py`).
  2. **Нулевой `session_id` на чистой БД HSQLDB:** в `ServerStorage` таблица `sessions` создаётся с `GENERATED BY DEFAULT AS IDENTITY`, где первое значение равно `0`. На чистом окружении CI первый вызов `register` возвращал `SUCCEED[0]`, который отбрасывался проверкой `if answer and isinstance(answer, int):` в `AccountManager.call_register` (в `call_login` при этом уже стояло `isinstance(answer, int)`). Аналогично `if not active_session:` в `AccountManager.call_logout` и `assert account.active_session` в `TestServerClientSystem.py` интерпретировали `0` как отсутствие сессии. Проверки исправлены на `isinstance(answer, int)` и `is None` / `is not None`.

После этих исправлений все **71 исходный тест** прошли на чистой базе в GitHub Actions. В текущей версии добавлен параметризованный тест на выбор порта для `ping`. Локально на чистой базе прошли все **77 тестов**.

### 4.2. Описание workflow `.github/workflows/static-analysis.yml`

- Триггеры: `push` и `pull_request`.
- Окружение: `ubuntu-latest`, Python 3.13 (`actions/setup-python@v7`), Temurin JDK 21 (`actions/setup-java@v6` для запуска системных тестов с `HomeTask04Java.jar`).
- Устанавливаются зависимости из `requirements.txt` и анализаторы (`black`, `flake8`, `flake8-cognitive-complexity`, `pyrefly`, `vulture`, `bandit`, `types-requests`).
- Все 6 проверок статического анализа и `pytest -v` выполняются строго последовательно с `set -o pipefail` и записью консольного вывода через `tee ci_logs/...` без `|| true` и `continue-on-error: true`. Падение любого шага немедленно завершает job с ошибкой.
- После успешного прохождения всех 7 шагов скрипт собирает единый структурированный отчёт `static-analysis-report.md` (метаданные коммита, версии инструментов, сводная таблица с кодами возврата `0` и полный консольный вывод каждой проверки), публикует его в `$GITHUB_STEP_SUMMARY` и загружает как artifact `static-analysis-report` (`actions/upload-artifact@v7`).
- После всех правок повторный последовательный запуск всей цепочки от `black` до `pytest` завершается с кодом возврата `0` без конфликтов между инструментами.
