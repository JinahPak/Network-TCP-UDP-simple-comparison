import socket, sys, os, time

PORT = 5002
CHUNK = 1024
TIMEOUT = 0.5      
MAX_RETRY = 10     
META, DATA, END = 0, 1, 2


def server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("0.0.0.0", PORT))
    print(f"[server] is waiting on {PORT}...")
    expected, f, total, start = 0, None, 0, None
    while True:
        pkt, addr = s.recvfrom(65535)
        seq = int.from_bytes(pkt[:4], "big")
        typ, payload = pkt[4], pkt[5:]
        if seq == expected:                     
            if typ == META:
                f = open("received_" + os.path.basename(payload.decode()), "wb")
                start = time.time()
            elif typ == DATA:
                f.write(payload)
                total += len(payload)
            expected += 1
            s.sendto(seq.to_bytes(4, "big"), addr)   
            if typ == END:
                f.close()
                print(f"[server] received {total} bytes, {time.time() - start:.3f} sec")
                return
        elif seq < expected:   
            s.sendto(seq.to_bytes(4, "big"), addr)


def send_pkt(s, addr, seq, typ, payload=b""):
    pkt = seq.to_bytes(4, "big") + bytes([typ]) + payload
    for _ in range(MAX_RETRY):
        s.sendto(pkt, addr)
        try:
            ack, _ = s.recvfrom(16)
            if int.from_bytes(ack, "big") == seq:
                return True
        except socket.timeout:
            pass 
    return False


def client(host, path):
    addr = (host, PORT)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(TIMEOUT)
    start = time.time()
    seq = 0
    if not send_pkt(s, addr, seq, META, os.path.basename(path).encode()):
        return print("[client] server hasn't responded")
    seq += 1
    with open(path, "rb") as f:
        while chunk := f.read(CHUNK):
            if not send_pkt(s, addr, seq, DATA, chunk):
                return print("[client] failed to send")
            seq += 1
    send_pkt(s, addr, seq, END)
    print(f"[client] sends {os.path.getsize(path)} bytes, {time.time() - start:.3f} sec")


if __name__ == "__main__":
    if sys.argv[1] == "server":
        server()
    else:
        client(sys.argv[2], sys.argv[3])
