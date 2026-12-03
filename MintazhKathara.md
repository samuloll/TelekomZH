# Mintazh megoldása (Kathara / Linux / Kea DHCP / iptables)

> Megjegyzés: A bemásolt szövegben a topológia ábrája nem szerepel, ezért a <...> helyőrzőknél a topológia ábrája (és a kathara linfo -n <node> / ip -br addr kimenete) alapján kell behelyettesíteni a pontos IP-címeket, interfészneveket és next-hop címeket.

## Hasznos alap- és ellenőrző parancsok

kathara linfo -n r1
ip -br addr
ip link
ip route

## 1. és 2. feladat - Statikus IPv4-címek beállítása (pc3, pc4 és routerek)

pc3:
ip addr add <PC3_IP>/<MASZK> dev <PC3_IF>
ip link set dev <PC3_IF> up

pc4:
ip addr add <PC4_IP>/<MASZK> dev <PC4_IF>
ip link set dev <PC4_IF> up

r4 (a DHCP szerver indítása előtt állítsd be az eth0 címet):
ip addr add 172.23.200.1/24 dev eth0
ip link set dev eth0 up
ip addr add <R4_ETH1_IP>/<MASZK> dev eth1
ip link set dev eth1 up

További routerek (r1, r2, stb.):
ip addr add <ROUTER_IP>/<MASZK> dev <IF>
ip link set dev <IF> up

Hibás IP törlése és újrapótlása:
ip addr del <ROSSZ_IP>/<MASZK> dev <IF>
ip addr add <HELYES_IP>/<MASZK> dev <IF>

## 3., 5., 6. és 7. feladat - Kea DHCPv4 szerver (r4) és kliensek (pc1, pc2)

r4:
mv /etc/kea/kea-dhcp4.conf /etc/kea/kea-dhcp4.conf.old

cat <<'EOF' > /etc/kea/kea-dhcp4.conf
{
  "Dhcp4": {
    "loggers": [
      {
        "name": "kea-dhcp4",
        "severity": "INFO",
        "output_options": [
          {
            "output": "/var/log/kea/dhcp4.log",
            "maxver": 10
          }
        ]
      }
    ],
    "interfaces-config": {
      "interfaces": [ "eth0" ]
    },
    "valid-lifetime": 1800,
    "max-valid-lifetime": 3600,
    "subnet4": [
      {
        "subnet": "172.23.200.0/24",
        "pools": [
          { "pool": "172.23.200.101 - 172.23.200.102" }
        ],
        "option-data": [
          { "name": "routers", "data": "172.23.200.1" },
          { "name": "subnet-mask", "data": "255.255.255.0" }
        ]
      }
    ]
  }
}
EOF

systemctl restart kea-dhcp4-server
systemctl status kea-dhcp4-server

pc1 és pc2:
dhclient -v

Módosítás után új címkérés (pc1 és pc2):
dhclient -r
dhclient -v

Ellenőrzés (pc1 és pc2):
ip -br addr
ip route
cat /var/lib/dhcp/dhclient.leases

## 8. és 9. feladat - Alapértelmezett útvonal (pc3, pc4) és hálózatonkénti route-ok

pc3:
ip route add default dev <PC3_IF> via <PC3_ROUTER_IP>

pc4:
ip route add default dev <PC4_IF> via <PC4_ROUTER_IP>

Minden routeren (csak azokra a hálózatokra, amelyekhez nem csatlakozik közvetlenül):
ip route add 172.23.200.0/24 dev <IF> via <NEXT_HOP_IP>
ip route add 172.23.110.0/24 dev <IF> via <NEXT_HOP_IP>
ip route add 172.23.49.0/24 dev <IF> via <NEXT_HOP_IP>
ip route add 64.122.52.0/24 dev <IF> via <NEXT_HOP_IP>
ip route add 98.208.131.0/24 dev <IF> via <NEXT_HOP_IP>
ip route add 218.112.156.0/24 dev <IF> via <NEXT_HOP_IP>

Ellenőrzés minden routeren:
ip route

## 10. és 11. feladat - ICMP echo-reply tiltása az r2 routeren

r2:
iptables -I FORWARD -t filter -p icmp --icmp-type echo-reply -s 172.23.200.101 -j DROP
iptables -I FORWARD -t filter -p icmp --icmp-type echo-reply -s 172.23.200.102 -j DROP
iptables -I FORWARD -t filter -p icmp --icmp-type echo-reply -s 172.23.200.1 -j DROP

Ellenőrzés r2-n:
iptables -S
iptables -L FORWARD -n -v

## 12. és 13. feladat - NAT (MASQUERADE)

r4:
iptables -A POSTROUTING -t nat -s 172.23.200.0/24 -o eth1 -j MASQUERADE

r2:
iptables -A POSTROUTING -t nat -s 172.23.110.0/24 -o eth1 -j MASQUERADE

Ellenőrzés:
iptables -t nat -S

## 14. és 15. feladat - Webszerver (pc3) és Port Forwarding (r1)

pc3:
systemctl start apache2
systemctl status apache2

r1:
iptables -A PREROUTING -t nat -d 218.112.156.2 -p tcp --dport 80 -j DNAT --to-destination <PC3_IP>:80

Tesztelés bármelyik másik eszközön:
links 218.112.156.2
