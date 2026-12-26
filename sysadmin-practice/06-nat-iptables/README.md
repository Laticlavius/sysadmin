# Lab 06 — NAT (MASQUERADE), FORWARD DROP и Port Forwarding (DNAT) в netns

## Цель
Построить роутер между двумя подсетями на network namespaces, включить маршрутизацию и NAT, настроить stateful-фаервол на FORWARD и опубликовать внутренний HTTP-сервер через DNAT.

## Схема
ns-client (10.10.10.2/24) --veth-cr/veth-rc--> ns-router (10.10.10.1/24, 172.16.0.1/24) --veth-rs/veth-sr--> ns-server (172.16.0.2/24:8000)
На роутере: ip_forward=1, POSTROUTING MASQUERADE (veth-rs), PREROUTING DNAT :8080 -> 172.16.0.2:8000, FORWARD policy DROP + ESTABLISHED,RELATED + veth-rc->veth-rs.

## Ход работы и диагностика
1. Подняты 3 netns и две veth-пары, назначены IP, подняты lo/veth, прописаны default route на клиенте и сервере.
2. До включения форвардинга: ping ns-client -> ns-server = 100% loss (транзит дропается ядром).
3. Включили `sysctl -w net.ipv4.ip_forward=1` и `iptables -t nat -A POSTROUTING -o veth-rs -j MASQUERADE` -> ping пошёл, TTL=63 (один хоп).
4. Политика `FORWARD DROP` снова оборвала транзит (счётчик drop). Добавили `ESTABLISHED,RELATED` и `-i veth-rc -o veth-rs -j ACCEPT` -> ping восстановился.
5. Подняли http.server :8000 в ns-server, добавили DNAT `-i veth-rc -p tcp --dport 8080 -j DNAT --to-destination 172.16.0.2:8000`.
6. `curl http://10.10.10.1:8080` из ns-client -> `remote-server-ok`.

## Выводы
- `ip_forward=1` обязателен для транзита между интерфейсами.
- `MASQUERADE` меняет source на внешний IP роутера, чтобы обратный трафик вернулся.
- Политика `FORWARD DROP` требует явных разрешений; stateful `ESTABLISHED,RELATED` пропускает ответы.
- `DNAT` в `PREROUTING` переписывает destination до маршрутизации.
- `ttl=63` — простой признак того, что пакет прошёл через один маршрутизатор.

## Evidence
- `evidence/router-state.txt`
- `evidence/ping-nat.txt`
- `evidence/curl-dnat.txt`
