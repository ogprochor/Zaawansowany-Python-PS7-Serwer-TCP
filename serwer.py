import socket
import threading
from datetime import datetime


def handle_client(client_socket, address):
    ip, port = address
    print(f"[+] Nowe polaczenie od {ip}:{port}")

    while True:
        try:
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break

            data = data.strip()
            print(f"[{ip}:{port}] Otrzymano: {data}")

            if data == "HELLO":
                response = f"HELLO, CLIENT {ip}:{port}"
            elif data == "TIME":
                now = datetime.now()
                response = now.strftime("%Y-%m-%d %H:%M:%S")
            elif data == "EXIT":
                response = "Zamykanie polaczenia"
                client_socket.send(response.encode('utf-8'))
                break
            else:
                response = "UNKNOWN COMMAND"

            client_socket.send(response.encode('utf-8'))

        except ConnectionResetError:
            break

    client_socket.close()
    print(f"[-] Polaczenie zamkniete {ip}:{port}")


def main():
    host = "127.0.0.1"
    port = 5555

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)

    print(f"Serwer nasluchuje na {host}:{port}")

    while True:
        client_socket, address = server.accept()
        client_thread = threading.Thread(target=handle_client, args=(client_socket, address))
        client_thread.start()


if __name__ == "__main__":
    main()