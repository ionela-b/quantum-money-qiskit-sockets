import socket
import pickle
import struct
from random import randint
from time import sleep
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# --- Configuration ---
PORT_LISTEN = 5002  # Port to listen for Client
PORT_BANK = 5003  # Port to send results to Bank


# --- Helper functions ---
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


def merchants():
    print("=== MERCHANT (Bob): Starting ===")

    simulator = AerSimulator()
    results_to_send = []

    # 1. Listen for Client
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', PORT_LISTEN))
    server_socket.listen(1)
    print("-> Waiting for Client to connect...")

    conn_client, addr_client = server_socket.accept()
    print(f"-> Client connected from {addr_client}")

    # 2. Receive and Process Qubits
    while True:
        data = recv_object(conn_client)
        if data is None: break

        serial, j, qc = data

        # --- MERCHANT LOGIC ---
        random_bit = randint(0, 1)

        # If random bit is 1, Merchant applies Hadamard to both before measuring
        #if random_bit == 1:
            #qc.h(0)
            #qc.h(1)

        # Measure both qubits (0 and 1) into classical bits (0 and 1)
        #qc.measure([0, 1], [0, 1])

        # If random bit is 1, Merchant applies Hadamard to both
        if random_bit == 1:
            qc.h(0)
            qc.h(1)

        #  SCENARIO: SIMULATE AN ATTACK (CHEATING)
        # Pretend Eve tampered with the qubit or Bob is cheating.
        # Apply an X gate (NOT) to flip the bit.
        # This destroys the original state set by the Bank.


        print("   [!] ATTACK: Tampering with Qubit 0...")
        qc.x(0)  #Bit Flip

        # Measure both qubits (0 and 1) into classical bits (0 and 1)
        qc.measure([0, 1], [0, 1])

        # Run Simulation
        compiled_circuit = transpile(qc, simulator)
        job = simulator.run(compiled_circuit, shots=1, memory=True)
        result_string = job.result().get_memory()[0]  # e.g., '10'

        # Parse Qiskit result 'c1c0' -> q2, q1
        meas_q2 = int(result_string[0])
        meas_q1 = int(result_string[1])

        print(f"   [Received Serial {serial} Pair {j}] -> Meas: {meas_q1}, {meas_q2} | Basis Choice: {random_bit}")

        # Store result to send to Bank later
        # Format: (serial, j, [m1, m2, basis])
        results_to_send.append((serial, j, [meas_q1, meas_q2, random_bit]))

    conn_client.close()
    server_socket.close()

    # 3. Send Results to Bank
    print("\n-> Connecting to Bank to send results...")
    sleep(2)  # Simulate delay
    try:
        sock_bank = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock_bank.connect(('localhost', PORT_BANK))

        for res in results_to_send:
            send_object(sock_bank, res)
            print(f"   [Sent Result for Serial {res[0]} Pair {res[1]}]")
            sleep(0.1)  # Small delay for stability

        sock_bank.close()
        print("-> All results sent to Bank.")

    except ConnectionRefusedError:
        print("Error: Bank is not listening. Ensure Bank script is running.")


if __name__ == "__main__":
    merchants()