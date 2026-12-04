import socket, sys, os, time

PORT = 5001
CHUNK = 4096


def recv_exact(conn, n):

    data = b""
    while len(data) < n:
        part = conn.recv(n - len(data))
        if not part:
            raise ConnectionError("Connection interrupted")
        data += part
    return data


def server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", PORT))
    s.listen(1)
    print(f"[server] {PORT} is waiting ...")
    conn, addr = s.accept()
    with conn:
        name_len = int.from_bytes(recv_exact(conn, 2), "big")
        name = recv_exact(conn, name_len).decode()
        size = int.from_bytes(recv_exact(conn, 8), "big")
        start = time.time()
        received = 0
        with open("received_" + os.path.basename(name), "wb") as f:
            while received < size:
                data = conn.recv(min(CHUNK, size - received))
                if not data:
                    break
                f.write(data)
                received += len(data)
    print(f"[server] receives {received}/{size} bytes, {time.time() - start:.3f} sec")


def client(host, path):
    size = os.path.getsize(path)
    name = os.path.basename(path).encode()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, PORT))
    start = time.time()
    s.sendall(len(name).to_bytes(2, "big") + name + size.to_bytes(8, "big"))
    with open(path, "rb") as f:
        while chunk := f.read(CHUNK):
            s.sendall(chunk)
    s.close()
    print(f"[client] sends {size} bytes, {time.time() - start:.3f} sec")


if __name__ == "__main__":
    if sys.argv[1] == "server":
        server()
    else:
        client(sys.argv[2], sys.argv[3])
