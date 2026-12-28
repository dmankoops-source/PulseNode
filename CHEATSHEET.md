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
