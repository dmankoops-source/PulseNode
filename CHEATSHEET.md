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
- `git init && git branch -M main` — инициализация репо и ветка main
- `git add <file> && git commit -m "msg"` — локальный коммит (сохранение в .git)
- `git remote add origin <ssh_url>` — привязка удалённого репозитория
- `git push -u origin main` — отправка ветки на GitHub

docker build -t pulsenode:v1 .
docker images
docker run -d --name pulsenode -p 8080:8080 pulsenode:v1
docker ps
docker port pulsenode
lsof -iTCP:8080 -sTCP:LISTEN -P
docker stop pulsenode
docker rm pulsenode
docker run -d --name pulsenode -p 8081:8080 pulsenode:v1

## Диагностика и принудительное удаление
docker ps -a
docker logs pulsenode
docker rm -f pulsenode

## Диагностика и принудительное удаление
docker ps -a
docker logs pulsenode
docker rm -f pulsenode
