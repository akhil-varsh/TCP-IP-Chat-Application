# TCP/IP Chat Application Architecture

## High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TCP/IP Chat System                                │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐                    ┌─────────────────┐
│   Client A      │◄──────────────────►│   Chat Server   │
│   (Alice)       │    TCP Connection   │   Port: 12345   │
└─────────────────┘                    │                 │
                                       │  ┌─────────────┐ │
┌─────────────────┐                    │  │ Main Thread │ │
│   Client B      │◄──────────────────►│  │ - Accept    │ │
│   (Bob)         │    TCP Connection   │  │   Clients   │ │
└─────────────────┘                    │  │ - Broadcast │ │
                                       │  │   Messages  │ │
┌─────────────────┐                    │  └─────────────┘ │
│   Client C      │◄──────────────────►│                 │
│   (Charlie)     │    TCP Connection   │  ┌─────────────┐ │
└─────────────────┘                    │  │Thread Pool  │ │
                                       │  │- Client 1   │ │
┌─────────────────┐                    │  │- Client 2   │ │
│   Client N      │◄──────────────────►│  │- Client 3   │ │
│   (...)         │    TCP Connection   │  │- Client N   │ │
└─────────────────┘                    │  └─────────────┘ │
                                       └─────────────────┘
```

## Detailed Component Architecture

### Server Architecture (server.py)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ChatServer Class                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐         │
│  │   Main Thread   │    │  Client Data    │    │   Utilities     │         │
│  │                 │    │                 │    │                 │         │
│  │ • start_server()│    │ • clients[]     │    │ • log_message() │         │
│  │ • accept loop   │    │ • usernames{}   │    │ • broadcast()   │         │
│  │ • socket bind   │    │ • server_socket │    │ • disconnect()  │         │
│  │ • listen(5)     │    │ • running flag  │    │ • shutdown()    │         │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘         │
│           │                       │                       │                │
│           └───────────────────────┼───────────────────────┘                │
│                                   │                                        │
│  ┌─────────────────────────────────┼─────────────────────────────────┐      │
│  │                    Client Handler Threads                        │      │
│  │                                 │                                 │      │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐   │      │
│  │  │   Thread 1      │  │   Thread 2      │  │   Thread N      │   │      │
│  │  │                 │  │                 │  │                 │   │      │
│  │  │ handle_client() │  │ handle_client() │  │ handle_client() │   │      │
│  │  │ • recv messages │  │ • recv messages │  │ • recv messages │   │      │
│  │  │ • authenticate  │  │ • authenticate  │  │ • authenticate  │   │      │
│  │  │ • message loop  │  │ • message loop  │  │ • message loop  │   │      │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘   │      │
│  └─────────────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Client Architecture (client.py)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ChatClient Class                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐         │
│  │   Main Thread   │    │  Connection     │    │   Utilities     │         │
│  │                 │    │                 │    │                 │         │
│  │ • start_chat()  │    │ • client_socket │    │ • connect()     │         │
│  │ • send_messages │    │ • host/port     │    │ • authenticate()│         │
│  │ • user input    │    │ • username      │    │ • disconnect()  │         │
│  │ • quit commands │    │ • connected flag│    │                 │         │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘         │
│           │                       │                       │                │
│           └───────────────────────┼───────────────────────┘                │
│                                   │                                        │
│  ┌─────────────────────────────────┼─────────────────────────────────┐      │
│  │                    Receiver Thread                               │      │
│  │                                 │                                 │      │
│  │  ┌─────────────────────────────────────────────────────────────┐ │      │
│  │  │                receive_messages()                           │ │      │
│  │  │                                                             │ │      │
│  │  │ • Continuous recv() loop                                    │ │      │
│  │  │ • Display incoming messages                                 │ │      │
│  │  │ • Handle server disconnection                               │ │      │
│  │  │ • Format message display                                    │ │      │
│  │  └─────────────────────────────────────────────────────────────┘ │      │
│  └─────────────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Communication Flow Diagram

```
Client A                    Server                      Client B
   │                          │                           │
   │ 1. TCP Connect           │                           │
   │─────────────────────────►│                           │
   │                          │                           │
   │ 2. "USERNAME" request    │                           │
   │◄─────────────────────────│                           │
   │                          │                           │
   │ 3. Send username         │                           │
   │─────────────────────────►│                           │
   │                          │ 4. Add to clients[]      │
   │                          │    Add to usernames{}    │
   │                          │                           │
   │ 5. Welcome message       │                           │
   │◄─────────────────────────│                           │
   │                          │                           │
   │                          │ 6. "Alice joined" ──────►│
   │                          │                           │
   │ 7. Send "Hello!"         │                           │
   │─────────────────────────►│                           │
   │                          │ 8. Broadcast message     │
   │                          │ "Alice: Hello!" ────────►│
   │                          │                           │
   │                          │ 9. "Bob: Hi Alice!" ◄────│
   │ 10. Receive message      │                           │
   │◄─────────────────────────│                           │
   │                          │                           │
   │ 11. Send "/quit"         │                           │
   │─────────────────────────►│                           │
   │                          │ 12. Remove from clients  │
   │                          │     Remove from usernames│
   │                          │                           │
   │                          │ 13. "Alice left" ───────►│
   │                          │                           │
   │ 14. Close connection     │                           │
   │◄─────────────────────────│                           │
```

## Threading Model

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Server Process                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         Main Thread                                 │   │
│  │                                                                     │   │
│  │  • Socket creation and binding                                      │   │
│  │  • Listen for connections                                           │   │
│  │  • Accept client connections                                        │   │
│  │  • Create new thread for each client                                │   │
│  │  • Handle server shutdown                                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                       │
│                                    │ spawn threads                         │
│                                    ▼                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      Client Handler Threads                        │   │
│  │                                                                     │   │
│  │  Thread 1 (Client A)    Thread 2 (Client B)    Thread N (Client N) │   │
│  │  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐ │   │
│  │  │ • Authentication│    │ • Authentication│    │ • Authentication│ │   │
│  │  │ • Message recv  │    │ • Message recv  │    │ • Message recv  │ │   │
│  │  │ • Broadcast call│    │ • Broadcast call│    │ • Broadcast call│ │   │
│  │  │ • Cleanup       │    │ • Cleanup       │    │ • Cleanup       │ │   │
│  │  └─────────────────┘    └─────────────────┘    └─────────────────┘ │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              Client Process                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         Main Thread                                 │   │
│  │                                                                     │   │
│  │  • Connection establishment                                         │   │
│  │  • Authentication                                                   │   │
│  │  • User input handling                                              │   │
│  │  • Send messages to server                                          │   │
│  │  • Handle quit commands                                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                       │
│                                    │ spawn thread                          │
│                                    ▼                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                       Receiver Thread                               │   │
│  │                                                                     │   │
│  │  • Continuous message receiving                                     │   │
│  │  • Display incoming messages                                        │   │
│  │  • Handle server disconnection                                      │   │
│  │  • Format message output                                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Data Structures

### Server Data Management

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            Server Data Structures                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  clients = []                    # List of active client sockets           │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ [socket1, socket2, socket3, ..., socketN]                          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  usernames = {}                  # Socket to username mapping              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ {                                                                   │   │
│  │   socket1: "Alice",                                                 │   │
│  │   socket2: "Bob",                                                   │   │
│  │   socket3: "Charlie",                                               │   │
│  │   ...                                                               │   │
│  │   socketN: "UserN"                                                  │   │
│  │ }                                                                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  server_socket                   # Main server socket                      │
│  running = True/False            # Server state flag                       │
│  host = "localhost"              # Server host address                     │
│  port = 12345                    # Server port number                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Network Protocol

### Message Format

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Message Protocol                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Authentication Phase:                                                      │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ Server → Client: "USERNAME"                                         │   │
│  │ Client → Server: "Alice"                                            │   │
│  │ Server → Client: "Welcome to the chat, Alice! Type messages..."    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Chat Messages:                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ Client → Server: "Hello everyone!"                                  │   │
│  │ Server → All Others: "Alice: Hello everyone!"                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  System Messages:                                                           │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ Server → All Clients: "Alice joined the chat!"                     │   │
│  │ Server → All Clients: "Alice left the chat."                       │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Encoding: UTF-8                                                            │
│  Max Message Size: 1024 bytes                                               │
│  Transport: TCP/IP                                                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Error Handling Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Error Handling                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Server Error Handling:                                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ • Socket binding errors                                             │   │
│  │ • Client connection failures                                        │   │
│  │ • Message transmission errors                                       │   │
│  │ • Unexpected client disconnections                                  │   │
│  │ • Thread synchronization issues                                     │   │
│  │ • Graceful shutdown handling                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Client Error Handling:                                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ • Connection refused errors                                         │   │
│  │ • Server disconnection handling                                     │   │
│  │ • Authentication failures                                           │   │
│  │ • Message send/receive errors                                       │   │
│  │ • User input validation                                             │   │
│  │ • Network timeout handling                                          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Scalability Considerations

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            Scalability Limits                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Current Architecture Limits:                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ • One thread per client (OS thread limit applies)                  │   │
│  │ • Memory usage grows linearly with client count                    │   │
│  │ • No message queuing or buffering                                   │   │
│  │ • Broadcast to all clients (O(n) complexity)                       │   │
│  │ • Single server instance (no clustering)                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Potential Improvements:                                                    │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ • Async I/O with asyncio                                           │   │
│  │ • Connection pooling                                                │   │
│  │ • Message queuing system                                            │   │
│  │ • Load balancing across multiple servers                           │   │
│  │ • Database integration for persistence                              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```