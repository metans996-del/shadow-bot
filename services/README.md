## ShadowBot (Тень) — деплой на VPS с systemd

### 1. Копирование файлов на VPS

- **Подготовить директорию на VPS**:
  - `mkdir -p /home/shadow`
  - при необходимости создать пользователя `shadow` и выдать права:
    - `sudo adduser shadow`
    - `sudo chown -R shadow:shadow /home/shadow`
- **Скопировать проект** (локально из каталога с `shadow_bot`):
  - `scp -r shadow_bot shadow@your-vps:/home/shadow/`

После этого на VPS проект должен оказаться в `/home/shadow/shadow_bot`.

### 2. Установка зависимостей

Войдите на VPS под пользователем `shadow` или с sudo:

- **Перейти в директорию проекта**:
  - `cd /home/shadow/shadow_bot`
- **Создать виртуальное окружение (опционально)**:
  - `python3 -m venv venv`
  - `source venv/bin/activate`
- **Установить зависимости**:
  - `pip install -r requirements.txt`

### 3. Настройка .env

- **Создайте файл `.env` в корне `shadow_bot`**:
  - `cd /home/shadow/shadow_bot`
  - `cp .env.example .env`
  - отредактируйте `.env`, указав:
    - `OPENROUTER_API_KEY="ваш_ключ"`
    - при желании обновите:
      - `MODEL_MAIN`
      - `MODEL_MUTATION`

### 4. Установка systemd-сервиса

Файл unit находится в `services/polling.service`.

- **Скопировать unit в systemd**:
  - `sudo cp /home/shadow/shadow_bot/services/polling.service /etc/systemd/system/shadowbot.service`
- **Перечитать конфигурацию systemd**:
  - `sudo systemctl daemon-reload`
- **Включить автозапуск и запустить сервис**:
  - `sudo systemctl enable shadowbot.service`
  - `sudo systemctl start shadowbot.service`

### 5. Просмотр логов

- **Статус сервиса**:
  - `sudo systemctl status shadowbot.service`
- **Логи через journalctl**:
  - `sudo journalctl -u shadowbot.service -f`

Скрытый журнал взаимодействий записывается в файл `memories.log` в корне проекта
(`/home/shadow/shadow_bot/memories.log`).

### 6. Обновление кода

При обновлении кода:

- **Остановить сервис (опционально)**:
  - `sudo systemctl stop shadowbot.service`
- **Обновить файлы** (с локальной машины):
  - `scp -r shadow_bot shadow@your-vps:/home/shadow/`
  - или обновить из git, если проект развёрнут из репозитория.
- **Перезапустить сервис**:
  - `sudo systemctl restart shadowbot.service`

Если вы меняли `polling.service`, не забудьте:

- `sudo cp /home/shadow/shadow_bot/services/polling.service /etc/systemd/system/shadowbot.service`
- `sudo systemctl daemon-reload`
- `sudo systemctl restart shadowbot.service`



