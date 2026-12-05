# File Transfer: TCP vs UDP

Two small Python programs that send a file from one computer to another.

- `tcp_transfer.py` uses TCP (port 5001)
- `udp_transfer.py` uses UDP (port 5002)

## How to run

1. Start the server first:

   ```
   python tcp_transfer.py server
   python udp_transfer.py server
   ```

2. On the other computer (terminal), run the client:

   ```
   python tcp_transfer.py client <server_ip> <file_path>
   python udp_transfer.py client <server_ip> <file_path>
   ```

The server saves the file as `received_<filename>`.
Both programs print how many bytes were sent and how long it took.

## How it works

**TCP:** The client sends the file name, the file size, and then the file in 4096-byte chunks. TCP makes sure all data arrives in order.

**UDP:** UDP is not reliable, so my own rules applied:
- The file is sent in 1024-byte packets, each with a sequence number.
- The server sends back an ACK for every packet.
- If the client gets no ACK in 0.5 seconds, it sends the packet again (up to 10 times).

## Language

Python 3
