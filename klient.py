import socket
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading


class ClientApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Klient TCP")
        self.root.geometry("500x400")

        self.socket = None
        self.connected = False

        # elementy GUI
        self.setup_gui()

    def setup_gui(self):
        # Ramka dla polaczenia
        frame_conn = tk.Frame(self.root)
        frame_conn.pack(pady=10)

        tk.Label(frame_conn, text="Adres:").pack(side=tk.LEFT)
        self.entry_ip = tk.Entry(frame_conn, width=15)
        self.entry_ip.insert(0, "127.0.0.1")
        self.entry_ip.pack(side=tk.LEFT, padx=5)

        tk.Label(frame_conn, text="Port:").pack(side=tk.LEFT)
        self.entry_port = tk.Entry(frame_conn, width=10)
        self.entry_port.insert(0, "5555")
        self.entry_port.pack(side=tk.LEFT, padx=5)

        self.btn_connect = tk.Button(frame_conn, text="Polacz", command=self.toggle_connection)
        self.btn_connect.pack(side=tk.LEFT, padx=10)

        # Pole tekstowe dla wiadomosci
        self.text_area = scrolledtext.ScrolledText(self.root, width=60, height=15)
        self.text_area.pack(pady=10)
        self.text_area.config(state='disabled')

        # Ramka dla komend
        frame_cmd = tk.Frame(self.root)
        frame_cmd.pack(pady=10)

        tk.Label(frame_cmd, text="Komenda:").pack(side=tk.LEFT)
        self.entry_cmd = tk.Entry(frame_cmd, width=40)
        self.entry_cmd.pack(side=tk.LEFT, padx=5)
        self.entry_cmd.bind("<Return>", lambda e: self.send_command())

        self.btn_send = tk.Button(frame_cmd, text="Wyslij", command=self.send_command)
        self.btn_send.pack(side=tk.LEFT)

        # Przyciski dla gotowych komend
        frame_buttons = tk.Frame(self.root)
        frame_buttons.pack(pady=5)

        commands = ["HELLO", "TIME", "EXIT"]
        for cmd in commands:
            btn = tk.Button(frame_buttons, text=cmd, width=10,
                            command=lambda c=cmd: self.set_command(c))
            btn.pack(side=tk.LEFT, padx=5)

    def toggle_connection(self):
        if not self.connected:
            self.connect()
        else:
            self.disconnect()

    def connect(self):
        try:
            ip = self.entry_ip.get()
            port = int(self.entry_port.get())

            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((ip, port))

            self.connected = True
            self.btn_connect.config(text="Rozlacz")
            self.entry_ip.config(state='disabled')
            self.entry_port.config(state='disabled')

            # Watek do odbierania wiadomosci
            self.receive_thread = threading.Thread(target=self.receive_messages)
            self.receive_thread.daemon = True
            self.receive_thread.start()

            self.display_message("Polaczono z serwerem")

        except Exception as e:
            messagebox.showerror("Blad", f"Nie mozna polaczyc: {e}")

    def disconnect(self):
        if self.socket:
            self.socket.close()
        self.connected = False
        self.btn_connect.config(text="Polacz")
        self.entry_ip.config(state='normal')
        self.entry_port.config(state='normal')
        self.display_message("Rozlaczono z serwerem")

    def receive_messages(self):
        while self.connected:
            try:
                data = self.socket.recv(1024).decode('utf-8')
                if data:
                    self.display_message(f"Serwer: {data}")
                    if "Zamykanie" in data:
                        self.root.after(100, self.disconnect)
            except:
                break

    def send_command(self):
        if not self.connected:
            messagebox.showwarning("Blad", "Najpierw polacz z serwerem")
            return

        command = self.entry_cmd.get().strip()
        if not command:
            return

        try:
            self.socket.send(command.encode('utf-8'))
            self.display_message(f"Wyslano: {command}")
            self.entry_cmd.delete(0, tk.END)

            if command == "EXIT":
                self.root.after(100, self.disconnect)

        except Exception as e:
            self.display_message(f"Blad wysylania: {e}")
            self.disconnect()

    def set_command(self, command):
        self.entry_cmd.delete(0, tk.END)
        self.entry_cmd.insert(0, command)

    def display_message(self, message):
        self.text_area.config(state='normal')
        self.text_area.insert(tk.END, message + "\n")
        self.text_area.see(tk.END)
        self.text_area.config(state='disabled')


def main():
    root = tk.Tk()
    app = ClientApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()