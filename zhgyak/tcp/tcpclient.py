import socket
import struct
import sys

# Szerver elérhetősége (ZH-n szükség szerint módosítandó a megadott címre/portra)
SERVER_ADDR = ('localhost', 10000)

def run_client(text: str, number: int):
    # 1. TCP socket létrehozása
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        print(f"Csatlakozás a szerverhez: {SERVER_ADDR}...")
        client_socket.connect(SERVER_ADDR)

        # 2. Adatok becsomagolása: '20s i' formátum
        # A szöveget bájtokká kell alakítani (.encode()).
        # A '20s' automatikusan kitölti null bájtokkal a fennmaradó helyet 20 bájtig.
        packer_send = struct.Struct('20s i')
        packed_data = packer_send.pack(text.encode('utf-8'), number)

        # 3. Küldés a szervernek
        client_socket.sendall(packed_data)
        print(f"Elküldve: szöveg='{text}', szám={number} (csomagméret: {len(packed_data)} bájt)")

        # 4. Válasz fogadása
        # A szerver a számértéknek megfelelő hosszúságú (Xs) választ küld vissza
        packer_recv = struct.Struct(f'{number}s')
        
        # Fogadjuk a pontos méretű választ
        response_bytes = client_socket.recv(packer_recv.size)
        
        # 5. Kicsomagolás és dekódolás
        unpacked_data = packer_recv.unpack(response_bytes)
        result_text = unpacked_data[0].decode('utf-8')

        print(f"Szerver válasza: {result_text}")

if __name__ == '__main__':
    # Tesztelés alapértelmezett vagy parancssori paraméterekkel:
    # Futtatás pl.: python client.py almafa 4
    sample_text = sys.argv[1] if len(sys.argv) > 1 else "almafa"
    sample_num = int(sys.argv[2]) if len(sys.argv) > 2 else 4

    run_client(sample_text, sample_num)