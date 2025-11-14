#!/usr/bin/env python3
"""
TCP/IP Chat Server
A multi-threaded chat server that handles multiple clients concurrently.
Broadcasts messages from any client to all connected clients.
"""

import socket
import threading
import time
from datetime import datetime

class ChatServer:
    def __init__(self, host='localhost', port=12345):
        """
        Initialize the chat server with host and port configuration.
        
        Args:
            host (str): Server host address
            port (int): Server port number
        """
        self.host = host
        self.port = port
        self.clients = []  # List to store connected client sockets
        self.usernames = {}  # Dictionary to map client sockets to usernames
        self.server_socket = None
        self.running = False
        
    def start_server(self):
        """
        Start the chat server and begin listening for client connections.
        """
        try:
            # Create TCP socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind socket to address and port
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)  # Allow up to 5 pending connections
            
            self.running = True
            self.log_message(f"Server started on {self.host}:{self.port}")
            self.log_message("Waiting for client connections...")
            
            # Accept client connections continuously
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    self.log_message(f"New connection from {client_address}")
                    
                    # Start a new thread to handle this client
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.error as e:
                    if self.running:
                        self.log_message(f"Error accepting connection: {e}")
                        
        except Exception as e:
            self.log_message(f"Server error: {e}")
        finally:
            self.shutdown_server()
    
    def handle_client(self, client_socket, client_address):
        """
        Handle communication with a connected client.
        
        Args:
            client_socket: The client's socket object
            client_address: The client's address tuple (IP, port)
        """
        username = None
        try:
            # Request username from client
            client_socket.send("USERNAME".encode('utf-8'))
            username = client_socket.recv(1024).decode('utf-8').strip()
            
            if not username:
                client_socket.send("ERROR: Username cannot be empty".encode('utf-8'))
                return
                
            # Add client to active connections
            self.clients.append(client_socket)
            self.usernames[client_socket] = username
            
            # Notify all clients about new user
            join_message = f"{username} joined the chat!"
            self.log_message(f"{username} ({client_address}) joined the chat")
            self.broadcast_message(join_message, exclude_client=client_socket)
            
            # Send welcome message to new client
            welcome_msg = f"Welcome to the chat, {username}! Type your messages below."
            client_socket.send(welcome_msg.encode('utf-8'))
            
            # Handle messages from this client
            while self.running:
                try:
                    message = client_socket.recv(1024).decode('utf-8')
                    if not message:
                        break
                        
                    # Format and broadcast the message
                    formatted_message = f"{username}: {message}"
                    self.log_message(f"Message from {username}: {message}")
                    self.broadcast_message(formatted_message, exclude_client=client_socket)
                    
                except socket.error:
                    break
                    
        except Exception as e:
            self.log_message(f"Error handling client {client_address}: {e}")
        finally:
            self.disconnect_client(client_socket, username)
    
    def broadcast_message(self, message, exclude_client=None):
        """
        Send a message to all connected clients except the excluded one.
        
        Args:
            message (str): Message to broadcast
            exclude_client: Client socket to exclude from broadcast
        """
        disconnected_clients = []
        
        for client in self.clients:
            if client != exclude_client:
                try:
                    client.send(message.encode('utf-8'))
                except socket.error:
                    # Mark client for removal if send fails
                    disconnected_clients.append(client)
        
        # Remove disconnected clients
        for client in disconnected_clients:
            self.disconnect_client(client, self.usernames.get(client, "Unknown"))
    
    def disconnect_client(self, client_socket, username):
        """
        Handle client disconnection and cleanup.
        
        Args:
            client_socket: The disconnecting client's socket
            username (str): The client's username
        """
        if client_socket in self.clients:
            self.clients.remove(client_socket)
            
        if client_socket in self.usernames:
            del self.usernames[client_socket]
            
        try:
            client_socket.close()
        except:
            pass
            
        if username and username != "Unknown":
            leave_message = f"{username} left the chat."
            self.log_message(f"{username} disconnected")
            self.broadcast_message(leave_message)
    
    def log_message(self, message):
        """
        Log server messages with timestamp.
        
        Args:
            message (str): Message to log
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def shutdown_server(self):
        """
        Gracefully shutdown the server and close all connections.
        """
        self.running = False
        self.log_message("Shutting down server...")
        
        # Close all client connections
        for client in self.clients[:]:
            try:
                client.close()
            except:
                pass
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        self.log_message("Server shutdown complete")

def main():
    """
    Main function to start the chat server.
    """
    print("=== TCP/IP Chat Server ===")
    print("Press Ctrl+C to stop the server\n")
    
    server = ChatServer()
    
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nReceived shutdown signal...")
        server.shutdown_server()
    except Exception as e:
        print(f"Server error: {e}")
        server.shutdown_server()

if __name__ == "__main__":
    main()