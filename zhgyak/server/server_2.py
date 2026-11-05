import select
import socket
import struct

ADDR = ("localhost", 10000)
packer = struct.Struct("4s i")  # 4 bájtos parancs (pl. IN, INCR, DECR) és 4 bájtos egész szám


def recv_exact(sock, size):
    """Addig olvas, amíg pontosan size byte meg nem érkezik (vagy a másik oldal bont)."""
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            return b""
        data += chunk
    return data


def select_server():
    """Egyszerre több klienssel foglalkozik: a select megmondja, melyik socketen van teendő."""
    current_value = 0  # A szerver által tárolt egész szám, kezdetben 0

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(ADDR)
        server.listen(5)
        print("Select szerver fut:", ADDR)

        inputs = [server]

        while True:
            readables, _, _ = select.select(inputs, [], [], 1.0)

            for s in readables:
                if s is server:  # új kliens csatlakozik
                    client, addr = server.accept()
                    inputs.append(client)
                    print("Új kliens:", addr)
                    continue

                # Kliens üzenetének pontos beolvasása (8 byte)
                msg = recv_exact(s, packer.size)

                if not msg:  # b"" -> a kliens bontotta a kapcsolatot
                    print("Egy kliens bontott")
                    s.close()
                    inputs.remove(s)
                    continue

                # Csomag kibontása és parancs feldolgozása
                raw_cmd, param = packer.unpack(msg)
                cmd = raw_cmd.decode("utf-8").rstrip("\x00").strip()

                if cmd == "IN":
                    current_value = param
                elif cmd == "INCR":
                    current_value += param
                elif cmd == "DECR":
                    current_value -= param

                print(f"{s.getpeername()}: {cmd} {param} -> Új érték: {current_value}")

                # A módosított érték visszaküldése bytesztringként
                s.sendall(str(current_value).encode("utf-8"))


if __name__ == "__main__":
    select_server()