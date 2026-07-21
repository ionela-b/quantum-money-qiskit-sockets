import socket
import pickle
import struct
from time import sleep

# --- Configuration ---
PORT_LISTEN = 5001  # Port to listen for Bank
PORT_SEND = 5002  # Port to send to Merchant


# --- Helper functions (Must be same as Bank) ---
def send_object(sock, data):
    serialized = pickle.dumps(data)
    sock.sendall(struct.pack('>I', len(serialized)))
    sock.sendall(serialized)


def recv_object(sock):
    raw_len = sock.recv(4)
    if not raw_len: return None
    msg_len = struct.unpack('>I', raw_len)[0]
    data = b''
    while len(data) < msg_len:
        packet = sock.recv(msg_len - len(data))
        if not packet: return None
        data += packet
    return pickle.loads(data)


def use_money():
    print("=== CLIENT (Eve): Starting ===")

    # 1. Setup Server to listen to Bank
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', PORT_LISTEN))
    server_socket.listen(1)
    print("-> Waiting for Bank to connect...")

    conn_bank, addr_bank = server_socket.accept()
    print(f"-> Bank connected from {addr_bank}")

    # 2. Connect to Merchant
    try:
        sock_merchant = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock_merchant.connect(('localhost', PORT_SEND))
        print("-> Connected to Merchant (Bob).")
    except ConnectionRefusedError:
        print("Error: Merchant is not running. Start Merchant first.")
        return

    # 3. Forward Loop
    print("-> Forwarding money...")
    count = 0
    while True:
        # Receive from Bank
        data = recv_object(conn_bank)
        if data is None:
            break  # Bank finished sending

        # Forward to Merchant
        send_object(sock_merchant, data)
        count += 1
        print(f"   [Forwarded Token Pair #{count}]")

    print("-> Transaction complete. Closing connections.")
    conn_bank.close()
    sock_merchant.close()
    server_socket.close()


if __name__ == "__main__":
    use_money()