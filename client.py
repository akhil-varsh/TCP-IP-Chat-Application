#!/usr/bin/env python3
"""
TCP/IP Chat Client
A client application that connects to the chat server and enables real-time messaging.
Handles sending and receiving messages concurrently using threading.
"""

import socket
import threading
import sys

class ChatClient:
    def __init__(self, host='localhost', port=12345):
        """
        Initialize the chat client with server connection details.
        
        Args:
            host (str): Server host address
            port (int): Server port number
        """
        self.host = host
        self.port = port
        self.client_socket = None
        self.username = None
        self.connected = False
        
    def connect_to_server(self):
        """
        Establish connection to the chat server.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            # Create TCP socket
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Connect to server
            self.client_socket.connect((self.host, self.port))
            self.connected = True
            
            print(f"Connected to chat server at {self.host}:{self.port}")
            return True
            
        except socket.error as e:
            print(f"Failed to connect to server: {e}")
            return False
    
    def authenticate(self):
        """
        Handle username authentication with the server.
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Wait for username request from server
            response = self.client_socket.recv(1024).decode('utf-8')
            
            if response == "USERNAME":
                # Prompt user for username
                while True:
                    username = input("Enter your username: ").strip()
                    if username:
                        self.username = username
                        break
                    print("Username cannot be empty. Please try again.")
                
                # Send username to server
                self.client_socket.send(username.encode('utf-8'))
                
                # Wait for server response
                response = self.client_socket.recv(1024).decode('utf-8')
                
                if response.startswith("ERROR"):
                    print(response)
                    return False
                else:
                    print(response)  # Welcome message
                    return True
            else:
                print(f"Unexpected server response: {response}")
                return False
                
        except socket.error as e:
            print(f"Authentication error: {e}")
            return False
    
    def receive_messages(self):
        """
        Continuously receive and display messages from the server.
        This function runs in a separate thread.
        """
        while self.connected:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                    
                # Display received message
                print(f"\n{message}")
                print(f"{self.username}: ", end="", flush=True)
                
            except socket.error:
                break
        
        self.connected = False
    
    def send_messages(self):
        """
        Handle user input and send messages to the server.
        This function runs in the main thread.
        """
        print("\n=== Chat Started ===")
        print("Type your messages below. Type '/quit' to exit.\n")
        
        while self.connected:
            try:
                # Get user input
                message = input(f"{self.username}: ")
                
                # Check for quit command
                if message.lower() in ['/quit', '/exit', '/q']:
                    print("Leaving chat...")
                    break
                
                # Send message to server (skip empty messages)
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
        """
        Disconnect from the server and cleanup resources.
        """
        self.connected = False
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        
        print("Disconnected from server.")
    
    def start_chat(self):
        """
        Main method to start the chat client.
        Handles connection, authentication, and message handling.
        """
        # Connect to server
        if not self.connect_to_server():
            return False
        
        # Authenticate with server
        if not self.authenticate():
            self.disconnect()
            return False
        
        # Start receiving messages in a separate thread
        receive_thread = threading.Thread(target=self.receive_messages)
        receive_thread.daemon = True
        receive_thread.start()
        
        # Handle sending messages in main thread
        self.send_messages()
        
        return True

def main():
    """
    Main function to start the chat client.
    """
    print("=== TCP/IP Chat Client ===")
    
    # Allow user to specify custom server address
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
    
    # Create and start client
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