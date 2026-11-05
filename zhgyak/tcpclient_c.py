import socket
import struct
import random
import json

SERVER_ADDR = ('localhost', 10000)
INPUT_FILE = 'input.json'

def main():
    # 1. JSON fájl betöltése
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 2. Véletlen szám generálása 1 és 3 között, majd konvertálás sztringgé
    random_num = random.randint(1, 3)
    key = str(random_num)
    print(f"Generált kulcs: '{key}'")

    # 3. Adatok kinyerése a JSON szótárból a kulcs alapján
    text, number = data[key]
    print(f"Kiválasztott adatok: szöveg='{text}', szám={number}")

    # 4. Formátumok definiálása: küldés '20s i', válasz '{number}s'
    packer_send = struct.Struct('20s i')
    packer_recv = struct.Struct(f'{number}s')

    # 5. Csatlakozás és kommunikáció
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(SERVER_ADDR)

        # Csomagolás és küldés
        packed_data = packer_send.pack(text.encode('utf-8'), number)
        client_socket.sendall(packed_data)

        # Válasz fogadása és dekódolása
        response_bytes = client_socket.recv(packer_recv.size)
        unpacked_data = packer_recv.unpack(response_bytes)
        result = unpacked_data[0].decode('utf-8')

        print(f"Szerver válasza: {result}")

if __name__ == '__main__':
    main()