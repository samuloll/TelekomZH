import socket
import struct
import random

SERVER_ADDR = ('localhost', 10000)
INPUT_FILE = 'input.txt'

def main():
    # 1. input.txt beolvasása soronként
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        # Levágjuk az üres karaktereket és kiszűrjük az üres sorokat
        lines = [line.strip() for line in f if line.strip()]

    # 2. Véletlen szám generálása 1 és 3 között (1-alapú sorszám)
    # Ha a fájlban nem pontosan 3 sor lenne, biztonságosabb a len(lines)-t használni:
    # selected_line_num = random.randint(1, len(lines))
    selected_line_num = random.randint(1, 3)
    print(f"Kiválasztott sorszám: {selected_line_num}")

    # A kiválasztott sor (0-alapú indexelés miatt: sorszám - 1)
    selected_line = lines[selected_line_num - 1]
    text, number_str = selected_line.split()
    number = int(number_str)

    print(f"Kiválasztott adat: szöveg='{text}', szám={number}")

    # 3. Formátumok beállítása: küldéshez '20s i', fogadáshoz '{number}s'
    packer_send = struct.Struct('20s i')
    packer_recv = struct.Struct(f'{number}s')

    # 4. Csatlakozás és kommunikáció a szerverrel
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(SERVER_ADDR)

        # Csomagolás és elküldés
        packed_data = packer_send.pack(text.encode('utf-8'), number)
        client_socket.sendall(packed_data)

        # Válasz fogadása és dekódolása
        response_bytes = client_socket.recv(packer_recv.size)
        unpacked_data = packer_recv.unpack(response_bytes)
        result = unpacked_data[0].decode('utf-8')

        print(f"Szerver válasza: {result}")

if __name__ == '__main__':
    main()