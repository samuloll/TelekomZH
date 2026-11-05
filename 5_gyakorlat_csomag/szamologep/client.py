import socket
import struct
import sys

packer = struct.Struct("i i c")                    # egyelore csak a 'Hello server' uzenet
server_addr = (sys.argv[1], int(sys.argv[2]))   # pl. python client.py localhost 10000
number1 = sys.argv[3]
number2 = int(sys.argv[5])
muvelet = sys.argv[4]
values = (int(number1), int(number2), muvelet.encode())
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect(server_addr)
    client.sendall(packer.pack(*values))
    (result, _, _)= packer.unpack(client.recv(packer.size))
    print("Received:", result)