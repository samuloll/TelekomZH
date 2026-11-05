import socket
import struct
import sys
import time

packer = struct.Struct("i i c")  # ket szam es a muveleti jel
# pl. python calc_client.py localhost 10000 6 x 7   (a szorzas jele itt x, mert a * a shellben mast jelent)
host, port, a, op, b = (
    sys.argv[1],
    int(sys.argv[2]),
    int(sys.argv[3]),
    sys.argv[4],
    int(sys.argv[5]),
)
op = "*" if op == "x" else op


socks = []
for i in range(1, 6):
    sock = socket.create_connection((host, port))
    print(f"{i}. kliens: csatlakozott")
    socks.append((i, sock))
start = time.time()
for i, sock in socks:
    sock.sendall(packer.pack(a, b, op.encode()))
    result, _, _ = packer.unpack(sock.recv(packer.size))
    time.sleep(2)
    print(f"{a} {op} {b} = {result}")
    
