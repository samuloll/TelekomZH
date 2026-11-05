import socket
import struct
import sys

SERVER_ADDR = ('localhost', 10000)

def run_udp_client(text: str, number: int):
    # 1. UDP socket létrehozása (SOCK_DGRAM)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
        
        # 2. Adat előkészítése és becsomagolása (20s i)
        packer_send = struct.Struct('20s i')
        packed_data = packer_send.pack(text.encode('utf-8'), number)

        # 3. Küldés sendto-val (nincs szükség előzetes connect()-re)
        client_socket.sendto(packed_data, SERVER_ADDR)
        print(f"Elküldve UDP-n {SERVER_ADDR} címre: szöveg='{text}', szám={number}")

        # 4. Válasz fogadása recvfrom-mal
        packer_recv = struct.Struct(f'{number}s')
        
        # Opcionális timeout beállítása, ha a csomag elveszne a hálózaton
        client_socket.settimeout(2.0)
        
        try:
            response_bytes, server = client_socket.recvfrom(packer_recv.size)
            
            # 5. Kicsomagolás és dekódolás
            unpacked_data = packer_recv.unpack(response_bytes)
            result_text = unpacked_data[0].decode('utf-8')
            print(f"Szerver ({server}) válasza: {result_text}")
        except socket.timeout:
            print("Időtúllépés: nem érkezett válasz a szervertől!")

if __name__ == '__main__':
    # Futtatható paraméterekkel vagy alapértelmezett értékekkel:
    sample_text = sys.argv[1] if len(sys.argv) > 1 else "kortefa"
    sample_num = int(sys.argv[2]) if len(sys.argv) > 2 else 3

    run_udp_client(sample_text, sample_num)