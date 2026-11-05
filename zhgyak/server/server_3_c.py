import select
import socket
import struct

TCP_ADDR = ("localhost", 10000)
UDP_SERVER_ADDR = ("localhost", 11000)

# TCP kliens formátuma: 4 bájtos parancs (IN, INCR, DECR) és 4 bájtos egész szám
packer_tcp = struct.Struct("4s i")

# UDP szerver formátumai: 5 bájtos parancs (PUSH, PLUS, MINUS) és 4 bájtos válasz
packer_udp_send = struct.Struct("5s i")
packer_udp_recv = struct.Struct("i")

# Parancsok lefordítása TCP -> UDP formátumra
CMD_TRANSLATION = {
    "IN": "PUSH",
    "INCR": "PLUS",
    "DECR": "MINUS",
}


def recv_exact(sock, size):
    """Addig olvas, amíg pontosan size byte meg nem érkezik (vagy a másik oldal bont)."""
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            return b""
        data += chunk
    return data


def proxy_server():
    """TCP Proxy szerver: fogadja a TCP klienseket, a parancsokat továbbítja az UDP szervernek,

    majd annak válaszát juttatja vissza a kliensnek.
    """
    # UDP socket létrehozása a háttérben futó UDP szerverrel való kommunikációhoz
    udp_client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_client.settimeout(2.0)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(TCP_ADDR)
        server.listen(5)
        print("TCP Proxy szerver fut:", TCP_ADDR)
        print("Backend UDP szerver címe:", UDP_SERVER_ADDR)

        inputs = [server]

        while True:
            readables, _, _ = select.select(inputs, [], [], 1.0)

            for s in readables:
                if s is server:  # Új TCP kliens csatlakozik
                    client, addr = server.accept()
                    inputs.append(client)
                    print("Új TCP kliens:", addr)
                    continue

                # Kliens üzenetének beolvasása (4s i -> 8 byte)
                msg = recv_exact(s, packer_tcp.size)

                if not msg:  # Kliens bontotta a kapcsolatot
                    print("Egy kliens bontott")
                    s.close()
                    inputs.remove(s)
                    continue

                # 1. Beérkező TCP kérés kicsomagolása
                raw_cmd, param = packer_tcp.unpack(msg)
                tcp_cmd = raw_cmd.decode("utf-8").rstrip("\x00").strip()

                if tcp_cmd not in CMD_TRANSLATION:
                    print(f"Ismeretlen parancs: {tcp_cmd}")
                    continue

                udp_cmd = CMD_TRANSLATION[tcp_cmd]
                print(
                    f"{s.getpeername()}: {tcp_cmd} {param} -> Továbbítás UDP-re: {udp_cmd} {param}"
                )

                # 2. Továbbítás az UDP backend szervernek (5s i)
                udp_payload = packer_udp_send.pack(udp_cmd.encode("utf-8"), param)
                udp_client.sendto(udp_payload, UDP_SERVER_ADDR)

                # 3. Válasz fogadása az UDP szervertől ('i' -> 4 byte)
                try:
                    resp_bytes, _ = udp_client.recvfrom(packer_udp_recv.size)
                    current_value = packer_udp_recv.unpack(resp_bytes)[0]
                    print(f"UDP válasz: {current_value}")

                    # 4. Érték visszaküldése a TCP kliensnek (bytesztring formátumban)
                    s.sendall(str(current_value).encode("utf-8"))

                except socket.timeout:
                    print("[!] Időtúllépés: nem érkezett válasz az UDP szervertől!")


if __name__ == "__main__":
    proxy_server()