



# Lab 05 — Nginx: 504 Gateway Timeout, failover и round-robin

## Цель
Настроить upstream из двух бэкендов, поймать 504 по таймауту, проверить failover упавшего узла и балансировку round-robin.

## Схема
curl :8089 -> Nginx (upstream lab_backend) -> 127.0.0.1:8081 (fast) / 127.0.0.1:8082 (slow/down)
Настройки: proxy_connect_timeout 1s; proxy_read_timeout 2s; proxy_next_upstream error;
Upstream: max_fails=1 fail_timeout=10s;

## Ход работы
1. Медленный бэкенд `slow_backend.py` на :8082 (sleep 5s) + быстрый http.server на :8081.
2. Конфиг `/etc/nginx/conf.d/lab-lb504.conf`, `nginx -t`, `systemctl reload nginx`.
3. Запросы на :8089: один уходит на :8081 (200 OK), второй на :8082 -> 504 за 2с.
4. В `lab-lb-error.log`: `upstream timed out (110: ...) while reading response header from upstream ... 8082`.
5. Убил :8082 -> `curl` на :8089 мгновенно отдаёт `200` с :8081 (~0.001s), в логе `connect() failed (111: ...)`.
6. Поднял второй бэкенд на :8082, переждал `fail_timeout` -> чередование `fast-backend-2` / `fast-backend-1`.

## Выводы
- 502 = отказ соединения (`111 ECONNREFUSED`), upstream не слушает порт.
- 504 = соединение принято, но нет ответа за `proxy_read_timeout` (`110 Connection timed out`).
- По умолчанию Nginx ретраит таймаут на другой сервер (`proxy_next_upstream error timeout`) и может скрыть 504 от клиента.
- `max_fails` + `fail_timeout` временно исключают упавший бэкенд из балансировки.

## Evidence
- `evidence/curl-1.txt`
- `evidence/curl-504.txt`
- `evidence/error-log.txt`
- `evidence/failover.txt`
- `evidence/round-robin.txt`
