# Lab 07 — Мониторинг: Prometheus + node_exporter + алерт NodeExporterDown

## Цель
Настроить сбор метрик с `node_exporter`, описать правило алерта на падение экспортера и разобрать инцидент: метрика `up == 0` + причина в `/api/v1/targets` и `journalctl`.

## Схема
node_exporter :9100 <- scrape 5s <- Prometheus :9090 -> rule NodeExporterDown (up{job="node"} == 0, for: 15s)

## Ход работы и диагностика
1. Установлены `prometheus`, `prometheus-node-exporter`.
2. В `/etc/prometheus/prometheus.yml` добавлен job `node` (`127.0.0.1:9100`, scrape 5s) и `rule_files: /etc/prometheus/alerts.yml`.
3. Правило `NodeExporterDown`: `expr: up{job="node"} == 0`, `for: 15s`, severity critical. Проверка `promtool check config/rules` -> SUCCESS.
4. До поломки: `up{job="node"} == 1`, `health: up`.
5. Остановили `prometheus-node-exporter` -> `up{job="node"}` стал `0`, в targets `health: down`, `lastError: dial tcp 127.0.0.1:9100: connect: connection refused`, в `journalctl` — `Deactivated successfully`.
6. Правило перешло в `firing`, алерт появился в `/api/v1/alerts`.
7. После `systemctl start` -> `up == 1`, алерт потух (`alerts: []`).

## Ошибки и выводы
- **Curl + `{}`:** без `-G --data-urlencode` curl ломает запрос с фигурными скобками (`parse error: unexpected "="`).
- **`[]` vs `0`:** `[]` — серия выпала из 5-минутного lookback (таргет не скрейпится); `0` — таргет в конфиге есть, но сервис лежит.
- **Несовпадение label:** в выражении алерта `job` должен совпадать с `job_name` в конфиге (`node`, а не `node_exporter`).
- **Тайминг:** до `firing` нужно пройти `scrape_interval` + `for` + `evaluation_interval`.

## Evidence
- `evidence/promtool-config-fixed.txt`, `evidence/promtool-rules-fixed.txt`
- `evidence/promql-up.txt` (1), `evidence/promql-up-down2.txt` (0), `evidence/promql-up-fixed2.txt` (1)
- `evidence/targets-down.txt` (health down + lastError)
- `evidence/node-exporter-logs.txt`
- `evidence/rules-firing.txt`, `evidence/alerts-firing2.txt`, `evidence/alerts-resolved2.txt`
