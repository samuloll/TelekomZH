import socket
import struct
import sys

packer = struct.Struct("20s i")                    # egyelore csak a 'Hello server' uzenet
server_addr = (sys.argv[1], int(sys.argv[2]))   # pl. python client.py localhost 10000
string = sys.argv[3]
number = int(sys.argv[4])
values = (string.encode(), number)
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect(server_addr)
    client.sendall(packer.pack(*values))
    size = len(values[0]) * values[1]
    print(size)
    data = client.recv(size)
    print("Received:", data.decode())
