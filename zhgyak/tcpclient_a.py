import socket
import struct
import random

SERVER_ADDR = ('localhost', 10000)

def main():
    # 1. Szöveg bekérése a felhasználótól
    text = input("Kérem a szöveget: ").strip()
    if not text:
        print("Hiba: Üres szöveg nem adható meg!")
        return

    # 2. Véletlen szám generálása
    # Legalább 1, legfeljebb a szöveg hossza (de maximum 20 a 20s limit miatt)
    max_len = min(len(text), 20)
    number = random.randint(1, max_len)
    print(f"Generált véletlen szám: {number}")

    # 3. Kapcsolódás a szerverhez és küldés
    packer_send = struct.Struct('20s i')
    packer_recv = struct.Struct(f'{number}s')

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(SERVER_ADDR)

        # Csomagolás és küldés (20s i)
        packed_data = packer_send.pack(text.encode('utf-8'), number)
        client_socket.sendall(packed_data)

        # Válasz fogadása (Xs)
        response_bytes = client_socket.recv(packer_recv.size)
        unpacked_data = packer_recv.unpack(response_bytes)
        result = unpacked_data[0].decode('utf-8')

        print(f"Szerver válasza: {result}")

if __name__ == '__main__':
    main()