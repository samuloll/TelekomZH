import socket
import struct
import random

ADDR = ("localhost", 11000)
packer_recv = struct.Struct("5s i")
packer_send = struct.Struct("i")


def buggy_udp_server():
    current_value = 0

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDR)
        print("Hibázó UDP szerver fut:", ADDR)

        while True:
            data, client_addr = server.recvfrom(packer_recv.size)
            if not data:
                continue

            raw_cmd, param = packer_recv.unpack(data)
            cmd = raw_cmd.decode("utf-8").rstrip("\x00").strip()

            # Véletlenszerű hiba hozzáadása a beérkezett számhoz (-1, 0 vagy 1)
            error_offset = random.choice([-1, 0, 1])
            noisy_param = param + error_offset

            if cmd == "PUSH":
                current_value = noisy_param
            elif cmd == "PLUS":
                current_value += noisy_param
            elif cmd == "MINUS":
                current_value -= noisy_param

            print(
                f"{client_addr}: {cmd} {param} (offset: {error_offset:+d}) -> Új érték: {current_value}"
            )

            # Válasz visszaküldése 'i' formátumban
            resp = packer_send.pack(current_value)
            server.sendto(resp, client_addr)


if __name__ == "__main__":
    buggy_udp_server()