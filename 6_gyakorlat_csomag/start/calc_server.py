import socket
import struct
import sys
import select
packer = struct.Struct("i i c")  # ket szam es a muveleti jel
ops = {
    b"+": lambda a, b: a + b,
    b"-": lambda a, b: a - b,
    b"*": lambda a, b: a * b,
    b"/": lambda a, b: a // b,
}
server_addr = ("", int(sys.argv[1]))  # pl. python calc_server.py 10000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(server_addr)
    server.listen(5)
    server.settimeout(1.0)  # Windowson a Ctrl+C csak igy szakitja meg az accept-et
    inputs = [server]
    while True:
        readables, _, _ = select.select(inputs, [], [], 1.0)
        for s in readables:
            if s is server:
                client, address = server.accept()
                inputs.append(client)
                continue
            data = s.recv(packer.size)
            if not data:
                    s.close()
                    inputs.remove(s)
                    continue
            a, b, op = packer.unpack(data)
            result = ops[op](a, b)
            s.sendall(packer.pack(result, 0, b"R"))
