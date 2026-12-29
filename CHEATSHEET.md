# DevOps Engineering Notes & Cheatsheet

## Docker (базовые команды)
- `docker run -d -p <порт_хоста>:<порт_контейнера> --name <имя> <образ>` — создать и запустить контейнер в фоне с пробросом порта
- `docker ps` — показать запущенные контейнеры (`-a` показать вообще все, включая остановленные и упавшие)
- `docker stop <имя>` — остановить работающий контейнер
- `docker rm -f <имя>` — принудительно остановить и удалить контейнер
- `docker logs -f <имя>` — смотреть логи контейнера в реальном времени

## Git & SSH
- `ssh-keygen -t ed25519 -C "EMAIL" -f ~/.ssh/id_ed25519_it` — генерация отдельного ключа
- `pbcopy < ~/.ssh/id_ed25519_it.pub` — копирование публичного ключа в буфер macOS
- `ssh -T git@github.com` — проверка авторизации на GitHub
- `git init && git branch -M main` — инициализация репо и ветка `main`
- `git add <file> && git commit -m "msg"` — локальный коммит (сохранение в `.git`)
- `git remote add origin <ssh_url>` — привязка удалённого репозитория
- `git push -u origin main` — отправка ветки на GitHub

## PulseNode (сборка, запуск и проверка)
```bash
docker build -t pulsenode:v1 .
docker images
docker run -d --name pulsenode -p 8080:8080 pulsenode:v1
docker ps
docker port pulsenode
lsof -iTCP:8080 -sTCP:LISTEN -P
docker stop pulsenode
docker rm pulsenode
docker run -d --name pulsenode -p 8081:8080 pulsenode:v1
```

### Что значит каждая команда (сборка и порты)
- `docker build -t pulsenode:v1 .` — собирает образ из `Dockerfile` в текущем каталоге (`.`) и вешает тег `pulsenode:v1`.
- `docker images` — показывает скачанные и собранные локальные образы, их размер и ID.
- `docker run -d --name pulsenode -p 8080:8080 pulsenode:v1` — запускает контейнер в фоне (`-d`), даёт имя `pulsenode` и пробрасывает порт `8080` хоста на `8080` контейнера.
- `docker ps` — выводит только активные контейнеры, их статус и проброшенные порты.
- `docker port pulsenode` — показывает точную таблицу маппинга портов для конкретного контейнера.
- `lsof -iTCP:8080 -sTCP:LISTEN -P` — проверяет на стороне macOS, какой процесс уже слушает TCP-порт `8080` (`-P` отключает имена служб, чтобы видеть числовой порт).
- `docker stop pulsenode` — штатно останавливает контейнер (сначала отправляет `SIGTERM`, код выхода обычно `143`).
- `docker rm pulsenode` — удаляет остановленный контейнер и его записываемый слой (работает только после остановки).
- `docker run -d --name pulsenode -p 8081:8080 pulsenode:v1` — пересоздаёт контейнер с тем же образом на свободном порту хоста `8081`, сохраняя внутренний порт `8080`.

## Диагностика и принудительное удаление
```bash
docker ps -a
docker logs pulsenode
docker rm -f pulsenode
```

### Что значит каждая команда (диагностика и очистка)
- `docker ps -a` — показывает все контейнеры, включая `Exited` и упавшие, вместе с кодом выхода (например, `Exited (137)`).
- `docker logs pulsenode` — читает `stdout` и `stderr` контейнера (для меток времени используют `docker logs -t --tail 50 pulsenode`).
- `docker inspect -f '{.State.Status} exit={.State.ExitCode} oom={.State.OOMKilled} restarts={.RestartCount}' pulsenode` — точечно проверяет статус, код завершения, флаг нехватки памяти (`OOMKilled`) и число перезапусков.
- `docker rm -f pulsenode` — принудительно останавливает (если жив) и удаляет контейнер за один шаг; использовать только после снятия логов и `inspect`.

### Коды выхода (шпаргалка)
- `0` — штатное завершение без ошибок.
- `1` — ошибка внутри приложения / необработанное исключение.
- `137` — `SIGKILL` (`128 + 9`); если `OOMKilled=false`, значит прибили извне/при остановке рантайма, а не по лимиту памяти.
- `143` — штатная остановка по `SIGTERM` (`128 + 15`).
## Рантайм, volumes и проверка живучести данных
```bash
docker ps -a
docker inspect -f '{{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} restarts={{.RestartCount}}' pulsenode
docker logs -t --tail 50 pulsenode
docker volume create pulsenode_data
docker volume inspect pulsenode_data
docker rm pulsenode
docker run -d --name pulsenode --restart unless-stopped -p 8081:8080 -v pulsenode_data:/app/data pulsenode:v1
docker inspect -f '{{range .Mounts}}{{.Type}} {{.Name}} -> {{.Destination}}{{println}}{{end}}' pulsenode
docker exec pulsenode sh -c 'mkdir -p /app/data && echo "run-1 $(date -u)" >> /app/data/events.log && cat /app/data/events.log'
docker rm -f pulsenode
docker run -d --name pulsenode --restart unless-stopped -p 8081:8080 -v pulsenode_data:/app/data pulsenode:v1
docker exec pulsenode cat /app/data/events.log
```

### Что делает каждая команда (по-русски)
- `docker ps -a` — показывает все контейнеры (и живые, и упавшие/остановленные) с кодом выхода.
- `docker inspect -f '...'` — достаёт точечные метаданные (статус, код выхода, флаг OOM, число рестартов) без чтения огромного JSON.
- `docker logs -t --tail 50 pulsenode` — выводит последние 50 строк логов с метками времени.
- `docker volume create pulsenode_data` — создаёт именованный том (volume) в рантайме, который живёт отдельно от контейнеров.
- `docker volume inspect pulsenode_data` — показывает драйвер, область видимости и внутренний mountpoint тома.
- `docker rm pulsenode` — удаляет уже остановленный контейнер, чтобы освободить его имя и метаданные.
- `docker run -d --name pulsenode --restart unless-stopped -p 8081:8080 -v pulsenode_data:/app/data pulsenode:v1` — запускает контейнер в фоне с автоперезапуском при сбоях, пробросом порта и монтированием тома в `/app/data`.
- `docker inspect -f '{{range .Mounts}}...'` — проверяет, какие тома/папки реально примонтированы внутрь контейнера.
- `docker exec pulsenode sh -c '...'` — выполняет команду внутри уже работающего контейнера (здесь — записывает тестовую строку в `/app/data/events.log`).
- `docker rm -f pulsenode` — принудительно сносит текущий контейнер вместе с его локальным слоем.
- `docker exec pulsenode cat /app/data/events.log` — читает файл из нового контейнера, доказывая, что данные пережили пересоздание.

## Переезд на compose.yaml и внешний том
- `docker rm -f pulsenode` — удаляет старый контейнер перед переходом на Compose.
- `docker compose up -d --build` — собирает образ при необходимости и поднимает сервисы из `compose.yaml` в фоне.
- `docker compose ps` — показывает состояние, порты и команду сервисов текущего проекта.
- `docker compose config --volumes` — проверяет тома, задействованные в конфигурации Compose.
- `docker exec pulsenode cat /app/data/events.log` — проверяет, что данные в томе сохранились после пересоздания.

## Конфигурация через .env и healthcheck
- `docker compose config` — проверяет итоговый конфиг после подстановки переменных из `.env`.
- `docker compose up -d --build` — пересоздаёт сервис с новыми переменными и политикой проверки здоровья.
- `docker inspect -f '{{.State.Health.Status}}' pulsenode` — показывает текущий статус healthcheck (`starting`, `healthy`, `unhealthy`).

## Git / CI / GHCR
- `git status` — ветка, незакоммиченные правки и синхронизация с `origin/main`
- `git remote -v` — текущий адрес `origin` (`fetch` / `push`)
- `git remote add origin <URL>` — привязать новый репозиторий (подставлять реальный URL без `< >`, для `PulseNode` уже привязан)
- `git branch -M main` — задать основную ветку `main`
- `git add .` — добавить изменения в индекс
- `git commit -m "..."` — сохранить коммит локально
- `git push -u origin main` — первый пуш с привязкой ветки (дальше хватит `git push`)
- `docker compose config -q` — проверить итоговый compose-конфиг
- `docker pull ghcr.io/dmankoops-source/pulsenode:latest` — затянуть образ из GHCR

## CD (выкладка на VPS) и обслуживание
- `docker compose pull` — скачивает свежий образ из GHCR на сервер (локально ничего не собирает).
- `docker compose up -d --remove-orphans` — пересоздаёт контейнеры с новым образом в фоне и удаляет «лишние» контейнеры от старых сервисов, которых больше нет в `compose.yaml`.
- `docker image prune -f` — удаляет старые висячие (неиспользуемые) образы, чтобы не забивался диск на VPS.
- `docker compose logs -f --tail=50` — показывает последние 50 строк логов сервисов в реальном времени (`Ctrl+C` для выхода).

## Полезное в Git
- `git rm -f <файл>` — удаляет файл и с диска, и из индекса Git (остаётся только закоммитить и запушить).
- `git log --oneline -n 5` — показывает 5 последних коммитов с короткими SHA (удобно, чтобы быстро найти нужный хэш для отката).
