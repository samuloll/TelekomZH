import socket
import struct

ADDR = ("localhost", 11000)
packer_recv = struct.Struct("5s i")  # 5 bájt parancs (PUSH, PLUS, MINUS) és 4 bájt egész szám
packer_send = struct.Struct("i")     # A válasz struct formátumban csomagolt egész szám


def udp_server():
    current_value = 0  # A szerver által tárolt egész szám, kezdetben 0

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDR)
        print("UDP szerver fut:", ADDR)

        while True:
            # Datagram és kliens címének fogadása (9 bájt)
            data, client_addr = server.recvfrom(packer_recv.size)
            if not data:
                continue

            # Csomag kicsomagolása és tisztítása
            raw_cmd, param = packer_recv.unpack(data)
            cmd = raw_cmd.decode("utf-8").rstrip("\x00").strip()

            # Parancsok értelmezése
            if cmd == "PUSH":
                current_value = param
            elif cmd == "PLUS":
                current_value += param
            elif cmd == "MINUS":
                current_value -= param

            print(f"{client_addr}: {cmd} {param} -> Új érték: {current_value}")

            # Válasz visszaküldése struct-ként ('i')
            resp = packer_send.pack(current_value)
            server.sendto(resp, client_addr)


if __name__ == "__main__":
    udp_server()