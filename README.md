# TCP/IP Chat Application

A simple real-time text chat system built with Python using socket and threading libraries. The application consists of a server that can handle multiple clients concurrently and clients that can send and receive messages in real-time.

## Features

### Server Features
- Handle multiple clients concurrently using threading
- Broadcast messages from any client to all connected clients
- Display connection, disconnection, and message logs with timestamps
- Graceful handling of client disconnections
- Username-based client identification

### Client Features
- Connect to server using IP address and port
- Username authentication before joining chat
- Send messages to server and receive broadcasts in real-time
- Display received messages with sender's username
- Simple commands for leaving the chat

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only built-in libraries)

## File Structure

```
chat-app/
├── server.py          # Server-side application
├── client.py          # Client-side application
└── README.md          # This file
```

## Installation

1. Clone or download the project files
2. Ensure Python 3.6+ is installed on your system
3. No additional packages need to be installed

## Usage

### Starting the Server

1. Open a terminal/command prompt
2. Navigate to the project directory
3. Run the server:

```bash
python server.py
```

The server will start on `localhost:12345` by default and display:
```
=== TCP/IP Chat Server ===
Press Ctrl+C to stop the server

[2024-11-06 10:30:15] Server started on localhost:12345
[2024-11-06 10:30:15] Waiting for client connections...
```

### Connecting Clients

1. Open a new terminal/command prompt for each client
2. Navigate to the project directory
3. Run the client:

```bash
python client.py
```

4. Follow the prompts:
   - Enter server IP (press Enter for localhost)
   - Enter server port (press Enter for 12345)
   - Enter your username

### Example Usage Session

**Server Terminal:**
```
=== TCP/IP Chat Server ===
Press Ctrl+C to stop the server

[2024-11-06 10:30:15] Server started on localhost:12345
[2024-11-06 10:30:15] Waiting for client connections...
[2024-11-06 10:30:20] New connection from ('127.0.0.1', 54321)
[2024-11-06 10:30:22] Alice (('127.0.0.1', 54321)) joined the chat
[2024-11-06 10:30:25] New connection from ('127.0.0.1', 54322)
[2024-11-06 10:30:27] Bob (('127.0.0.1', 54322)) joined the chat
[2024-11-06 10:30:30] Message from Alice: Hello everyone!
[2024-11-06 10:30:35] Message from Bob: Hi Alice!
```

**Client 1 Terminal (Alice):**
```
=== TCP/IP Chat Client ===
Enter server IP (press Enter for localhost): 
Enter server port (press Enter for 12345): 
Connected to chat server at localhost:12345
Enter your username: Alice
Welcome to the chat, Alice! Type your messages below.

=== Chat Started ===
Type your messages below. Type '/quit' to exit.

Alice: Hello everyone!

Bob joined the chat!
Alice: 
Bob: Hi Alice!
Alice: How are you doing?
Alice: /quit
Leaving chat...
Disconnected from server.
```

**Client 2 Terminal (Bob):**
```
=== TCP/IP Chat Client ===
Enter server IP (press Enter for localhost): 
Enter server port (press Enter for 12345): 
Connected to chat server at localhost:12345
Enter your username: Bob
Welcome to the chat, Bob! Type your messages below.

=== Chat Started ===
Type your messages below. Type '/quit' to exit.

Alice: Hello everyone!
Bob: Hi Alice!

Alice: How are you doing?
Bob: I'm doing great, thanks!

Alice left the chat.
Bob: /quit
Leaving chat...
Disconnected from server.
```

## Commands

### Client Commands
- `/quit`, `/exit`, `/q` - Leave the chat and disconnect from server
- `Ctrl+C` - Force quit the client

### Server Commands
- `Ctrl+C` - Gracefully shutdown the server and disconnect all clients

## Technical Details

### Architecture
- **Protocol**: TCP/IPv4
- **Default Port**: 12345
- **Threading**: Server uses one thread per client connection
- **Encoding**: UTF-8 for all message transmission

### Communication Flow
1. Client connects to server
2. Server requests username
3. Client sends username
4. Server adds client to active connections and broadcasts join message
5. Client can send messages which are broadcasted to all other clients
6. Server handles disconnections and notifies remaining clients

### Error Handling
- Network connection errors
- Client disconnections (graceful and unexpected)
- Invalid usernames
- Server shutdown scenarios

## Customization

### Changing Server Configuration
Edit the `ChatServer` initialization in `server.py`:
```python
server = ChatServer(host='0.0.0.0', port=8080)  # Listen on all interfaces, port 8080
```

### Changing Client Configuration
Modify the default values in `client.py` or enter them when prompted:
```python
client = ChatClient(host='192.168.1.100', port=8080)  # Connect to specific IP and port
```

## Troubleshooting

### Common Issues

1. **"Address already in use" error**
   - Wait a few seconds and try again
   - Make sure no other instance of the server is running
   - Try a different port number

2. **"Connection refused" error**
   - Ensure the server is running before starting clients
   - Check that the IP address and port are correct
   - Verify firewall settings

3. **Messages not appearing**
   - Check network connectivity
   - Ensure all clients are connected to the same server
   - Try restarting the client

### Testing Locally
1. Start the server in one terminal
2. Open multiple terminals and run the client in each
3. Test messaging between different client instances

### Testing Over Network
1. Start server on one machine
2. Note the server machine's IP address
3. Run clients on other machines, entering the server's IP when prompted
4. Ensure firewall allows connections on the chosen port

## Limitations

- No message history/persistence
- No private messaging
- No user authentication beyond username
- No message encryption (messages sent in plain text)
- Limited to text messages only
- No file transfer capabilities

## Future Enhancements

Potential improvements that could be added:
- Message encryption
- GUI interface using Tkinter
- Private messaging functionality
- Message history and logging
- User authentication system
- File transfer capabilities
- Emoji and rich text support

## License

This project is provided as-is for educational purposes. Feel free to modify and distribute as needed.