Nginx reverse proxy + разбор 502

## Цель
Поднять Nginx как reverse proxy на Python-бэкенд, сломать upstream, получить 502 Bad Gateway, найти причину в error.log и починить.

## Схема
curl :8088 -> Nginx -> Python http.server 127.0.0.1:8081

## Ход работы и диагностика
1. Бэкенд: `python3 -m http.server 8081 --bind 127.0.0.1`
2. Конфиг `/etc/nginx/conf.d/lab-proxy.conf`: `listen 8088; proxy_pass http://127.0.0.1:8081;`
3. `sudo nginx -t` -> syntax ok; `sudo systemctl reload nginx`
4. До поломки: `curl -I http://127.0.0.1:8088` -> 200 OK
5. Убил бэкенд -> `curl -i http://127.0.0.1:8088` -> 502 Bad Gateway
6. В `/var/log/nginx/lab-error.log`: `connect() failed (111: ...) while connecting to upstream "http://127.0.0.1:8081"` (111 = ECONNREFUSED)
7. Поднял бэкенд обратно -> снова 200 OK

## Выводы
- 502 = Nginx жив, upstream недоступен/отказал в соединении
- 504 = upstream не ответил вовремя (timeout)
- Порядок диагностики: `nginx -t` -> `ss -lntp` -> `tail error.log` -> `curl -I`

## Evidence
- `evidence/nginx-t.txt`
- `evidence/curl-502.txt`
- `evidence/error-log.txt`
- `evidence/ports.txt`
- `evidence/curl-fixed.txt`
