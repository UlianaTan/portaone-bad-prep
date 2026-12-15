# Локальна лабораторія

Для перших вправ достатньо Bash і Python. Для Ubuntu, SSH та PostgreSQL потрібен Docker із Compose. На Mac відкрий Docker Desktop і перевір `docker info` та `docker compose version`. Усі команди нижче запускай із кореня репозиторію, якщо не зазначено інакше. [Встановлення Docker Desktop для Mac](https://docs.docker.com/desktop/setup/install/mac-install/)

## Ubuntu

```bash
docker run --rm -it -v "$PWD/lab:/lab:ro" ubuntu:24.04 bash
```

У контейнері `uname -s` покаже Linux. `ls /lab` покаже навчальні файли, зокрема calls.log. Записуй нові файли у `/tmp` або домашню папку контейнера. При виході `exit` контейнер цього сценарію очищається. Для systemd можна використовувати навчальну Ubuntu VM.

## SSH

Запускаємо сервер лише на 127.0.0.1. Створи окрему пару ключів для вправи, файли залишаться в ігнорованій Git папці work. Вкажи парольну фразу, якщо хочеш відпрацювати її введення. Команду генерації виконай один раз.

```bash
mkdir -p work
ssh-keygen -t ed25519 -f work/bad_lab_key -C portaone-local-lab
docker compose -f lab/compose.yaml up -d --build ssh
docker compose -f lab/compose.yaml exec -T ssh sh -c '
    cat > /home/student/.ssh/authorized_keys &&
    chown student:student /home/student/.ssh/authorized_keys &&
    chmod 600 /home/student/.ssh/authorized_keys
' < work/bad_lab_key.pub
docker compose -f lab/compose.yaml exec ssh ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
ssh -p 2222 -i work/bad_lab_key -o IdentitiesOnly=yes \
  -o UserKnownHostsFile=work/known_hosts -o HostKeyAlgorithms=ssh-ed25519 student@127.0.0.1
```

При першому вході порівняй запропонований відбиток із попереднім виведенням ssh-keygen. Усередині виконай `whoami`, `pwd`, `ls -ld ~/.ssh`, створи файл через редактор, вийди `exit`. Якщо після перевідтворення контейнера ключ змінився, звір новий відбиток із сервером і видали старий запис командою `ssh-keygen -R '[127.0.0.1]:2222' -f work/known_hosts`.

## PostgreSQL

```bash
docker compose -f lab/compose.yaml up -d db
docker compose -f lab/compose.yaml exec db pg_isready -U postgres
```

Дочекайся accepting connections. Відкрий `docker compose -f lab/compose.yaml exec db psql -U postgres`. Виконай наступне один раз на свіжому навчальному сервері.

```sql
CREATE DATABASE calls_lab;
CREATE ROLE report_reader LOGIN PASSWORD 'training-reader';
\c calls_lab
\q
```

Завантаж модель однією транзакцією. Прапорець `-v ON_ERROR_STOP=1` зупиняє скрипт на помилці. Початковий стан завантажується один раз у порожню БД.

```bash
cat lab/schema.sql lab/seed.sql | docker compose -f lab/compose.yaml exec -T db \
    psql -U postgres -d calls_lab -v ON_ERROR_STOP=1 -1 -f -
docker compose -f lab/compose.yaml exec db psql -U postgres -d calls_lab \
    -v ON_ERROR_STOP=1 -c 'GRANT CONNECT ON DATABASE calls_lab TO report_reader' \
    -c 'GRANT USAGE ON SCHEMA public TO report_reader' \
    -c 'GRANT SELECT ON customers, calls TO report_reader'
```

Для інтерактивних вправ відкрий `docker compose -f lab/compose.yaml exec db psql -U postgres -d calls_lab`. `\dt` покаже таблиці, `\d calls` — схему, `\q` — вихід. Запусти читальний розв’язок напряму:

```bash
docker compose -f lab/compose.yaml exec -T db psql -U postgres -d calls_lab \
    -v ON_ERROR_STOP=1 < solutions/sql/3.sql
```

### Підключення з Python

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'psycopg[binary]>=3.2,<4'
PGHOST=127.0.0.1 PGPORT=55432 PGDATABASE=calls_lab PGUSER=report_reader \
    PGPASSWORD=training-reader python lab/report.py Ada
```

Очікуй `Ada: 3 дзвінків, 180 секунд`. Для Oleh — 0 дзвінків, 0 секунд. Роль report_reader читає таблиці. Для INSERT/UPDATE/DELETE підготуй окрему навчальну роль редактора з відповідними GRANT на calls та спробуй параметризований INSERT усередині транзакції. Наведені паролі використовуються тільки для локальної лабораторії. `docker compose -f lab/compose.yaml down` зупиняє сервіси та зберігає БД у volume.

### Два сеанси та план

Відкрий psql як postgres у двох терміналах. У першому `BEGIN; UPDATE calls SET seconds = 61 WHERE id = 101;`. У другому `SELECT seconds FROM calls WHERE id = 101;` має повернути 60. Після COMMIT у першому наступний SELECT у другому поверне 61. Поверни 60 окремим UPDATE. Повтори з ROLLBACK. Окремо порівняй EXPLAIN до і після створення індексу з SQL-модуля.
