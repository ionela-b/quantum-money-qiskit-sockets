import socket
import pickle
import struct
from random import randint
from time import sleep
from qiskit import QuantumCircuit

# --- Configuration ---
M = 8  # Number of serials
N = 2  # Number of pairs per serial
PORT_CLIENT = 5001  # Port to send data to Client
PORT_LISTEN = 5003  # Port to receive data from Merchant


# --- Helper to send data over socket ---
def send_object(sock, data):
    # Serialize the object
    serialized = pickle.dumps(data)
    # Send length of data first (so receiver knows how much to read)
    sock.sendall(struct.pack('>I', len(serialized)))
    sock.sendall(serialized)


# --- Helper to receive data over socket ---
def recv_object(sock):
    # Read length (4 bytes)
    raw_len = sock.recv(4)
    if not raw_len: return None
    msg_len = struct.unpack('>I', raw_len)[0]
    # Read payload
    data = b''
    while len(data) < msg_len:
        packet = sock.recv(msg_len - len(data))
        if not packet: return None
        data += packet
    return pickle.loads(data)


# --- Bank Logic ---
cheating = 0
Bank_bits2 = [[] for i in range(M)]
Bank_bits = [[] for i in range(M)]
Bank_basis = [[] for j in range(M)]


def distributing_money():
    global cheating
    print("=== BANK: Initializing Money Generation ===")

    # 1. Connect to Client (Eve) to send qubits
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect(('localhost', PORT_CLIENT))
        print("-> Connected to Client (Eve).")
    except ConnectionRefusedError:
        print("Error: Could not connect to Client. Please run Client script first.")
        return

    # 2. Prepare and Send Qubits
    for serial in range(M):
        for j in range(N):
            # Generate Random Secrets
            random_bit1 = randint(0, 1)
            random_bit2 = randint(0, 1)
            random_basis = randint(0, 1)

            # Store Secrets
            Bank_bits[serial].append(random_bit1)
            Bank_bits2[serial].append(random_bit2)
            Bank_basis[serial].append(random_basis)

            # Create Quantum Circuit (2 qubits)
            # q0 represents q1, q1 represents q2
            qc = QuantumCircuit(2, 2)

            # Apply X gates (Bits)
            if random_bit1 == 1: qc.x(0)
            if random_bit2 == 1: qc.x(1)

            # Apply H gates (Basis)
            if random_basis == 1:
                qc.h(0)
            else:
                qc.h(1)

            # Send the Circuit to Client
            # We send a tuple: (serial, j, circuit_object)
            send_object(client_socket, (serial, j, qc))

    print("-> Bank sent all qubits to Client.")
    client_socket.close()

    # 3. Listen for Results from Merchant (Bob)
    print("-> Bank waiting for results from Merchant...")
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', PORT_LISTEN))
    server_socket.listen(1)

    conn, addr = server_socket.accept()
    print(f"-> Connected to Merchant: {addr}")

    # 4. Verify Results
    while True:
        data = recv_object(conn)
        if data is None: break  # End of transmission

        # Unpack data: (serial, pair_index, [m1, m2, merchant_basis])
        serial, j, outcomes = data

        # --- VERIFICATION LOGIC ---
        # outcomes format: [meas_q1, meas_q2, merchant_random_bit]

        if outcomes[2] == 0:
            which_qubit_to_check = Bank_basis[serial][j]
            if which_qubit_to_check == 0:  # Check q1
                if Bank_bits[serial][j] != outcomes[0]:
                    print(f"CHEAT: Serial {serial}, Pair {j} -> q1 mismatch")
                    cheating += 1
            else:  # Check q2
                if Bank_bits2[serial][j] != outcomes[1]:
                    print(f"CHEAT: Serial {serial}, Pair {j} -> q2 mismatch")
                    cheating += 1
        else:
            which_qubit_to_check = 1 - Bank_basis[serial][j]
            if which_qubit_to_check == 0:  # Check q1
                if Bank_bits[serial][j] != outcomes[0]:
                    print(f"CHEAT: Serial {serial}, Pair {j} -> q1 mismatch")
                    cheating += 1
            else:  # Check q2
                if Bank_bits2[serial][j] != outcomes[1]:
                    print(f"CHEAT: Serial {serial}, Pair {j} -> q2 mismatch")
                    cheating += 1

    conn.close()
    server_socket.close()

    if cheating > 0:
        print(f"FAILURE: Cheating detected! Count: {cheating}")
    else:
        print("SUCCESS: No cheating detected. Money accepted!")
    print("End of protocol.")


if __name__ == "__main__":
    distributing_money()