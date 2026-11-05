import socket
import json
import struct
import sys



with open('users.json', 'r') as f:
    USERS = json.load(f)

packer = struct.Struct("12s i")                    # egyelore csak a 'Hello server' uzenet
server_addr = ("localhost", int(sys.argv[1]))   # pl. python server.py 10000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(server_addr)
    sock.listen(1)
    sock.settimeout(1.0)                         # Windowson a Ctrl+C csak igy szakitja meg az accept-et

    try:
        while True:
            try:
                client, client_addr = sock.accept()
                print(f"Connected: {client_addr[0]}:{client_addr[1]}")
                with client:
                    (greeting, user_id) = packer.unpack(client.recv(packer.size))
                    print(user_id)
                    print(f"Received: {greeting.decode()} from user {user_id}")
                    name = USERS.get(str(user_id), "ismeretlen")
                    client.sendall(f"Hello {name}".encode())
            except TimeoutError:                 # 1 mp alatt nem jott kliens: varunk tovabb
                pass
    except KeyboardInterrupt:
        print("Server stopped")
