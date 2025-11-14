#!/usr/bin/env python3
import socket
import threading
import sys

class ChatClient:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.client_socket = None
        self.username = None
        self.connected = False
        
    def connect_to_server(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.connected = True
            print(f"Connected to chat server at {self.host}:{self.port}")
            return True
        except socket.error as e:
            print(f"Failed to connect to server: {e}")
            return False
    
    def authenticate(self):
        try:
            response = self.client_socket.recv(1024).decode('utf-8')
            if response == "USERNAME":
                while True:
                    username = input("Enter your username: ").strip()
                    if username:
                        self.username = username
                        break
                    print("Username cannot be empty. Please try again.")
                self.client_socket.send(username.encode('utf-8'))
                response = self.client_socket.recv(1024).decode('utf-8')
                if response.startswith("ERROR"):
                    print(response)
                    return False
                else:
                    print(response)
                    return True
            else:
                print(f"Unexpected server response: {response}")
                return False
        except socket.error as e:
            print(f"Authentication error: {e}")
            return False
    
    def receive_messages(self):
        while self.connected:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                print(f"\n{message}")
                print(f"{self.username}: ", end="", flush=True)
            except socket.error:
                break
        self.connected = False
    
    def send_messages(self):
        print("\n=== Chat Started ===")
        print("Type your messages below. Type '/quit' to exit.\n")
        while self.connected:
            try:
                message = input(f"{self.username}: ")
                if message.lower() in ['/quit', '/exit', '/q']:
                    print("Leaving chat...")
                    break
                if message.strip():
                    self.client_socket.send(message.encode('utf-8'))
            except KeyboardInterrupt:
                print("\nLeaving chat...")
                break
            except socket.error as e:
                print(f"Error sending message: {e}")
                break
        self.disconnect()
    
    def disconnect(self):
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        print("Disconnected from server.")
    
    def start_chat(self):
        if not self.connect_to_server():
            return False
        if not self.authenticate():
            self.disconnect()
            return False
        receive_thread = threading.Thread(target=self.receive_messages)
        receive_thread.daemon = True
        receive_thread.start()
        self.send_messages()
        return True

def main():
    print("=== TCP/IP Chat Client ===")
    host = input("Enter server IP (press Enter for localhost): ").strip()
    if not host:
        host = 'localhost'
    port_input = input("Enter server port (press Enter for 12345): ").strip()
    if port_input:
        try:
            port = int(port_input)
        except ValueError:
            print("Invalid port number. Using default port 12345.")
            port = 12345
    else:
        port = 12345
    client = ChatClient(host, port)
    try:
        success = client.start_chat()
        if not success:
            print("Failed to start chat session.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nChat interrupted by user.")
        client.disconnect()
    except Exception as e:
        print(f"Client error: {e}")
        client.disconnect()
        sys.exit(1)

if __name__ == "__main__":
    main()
