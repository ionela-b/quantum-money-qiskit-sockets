============================================================
QUANTUM TOKEN VERIFICATION PROTOCOL (Quantum Money Scheme)
============================================================

Student: Ionela Balint
Course: Quantum Communications and Cryptography
Date: January 2026

------------------------------------------------------------
1. PREREQUISITES
------------------------------------------------------------
To run this project, you need Python (version 3.13.9) and the Qiskit libraries installed.

Installation command:
   pip install qiskit qiskit-aer

------------------------------------------------------------
2. PROJECT STRUCTURE
------------------------------------------------------------
The project simulates a distributed system consisting of 3 components (scripts):

1. QuantumTokenMerchant.py  -> The Merchant (Verifier). It listens for the Client.
2. QuantumTokenClient.py    -> The Client (Wallet/Eve). Acts as a middleman between Bank and Merchant.
3. QuantumTokenBank.py      -> The Bank (Generator). Initiates the transaction and verifies the money.

------------------------------------------------------------
3. HOW TO RUN
------------------------------------------------------------
Since the scripts communicate via TCP Sockets, the execution order is important.

Step 1: Open 3 separate terminal windows (consoles).

Step 2: In Terminal 1, run the Merchant (this must start first to listen):
   python QuantumTokenMerchant.py

Step 3: In Terminal 2, run the Client (connects to Merchant, waits for Bank):
   python QuantumTokenClient.py

Step 4: In Terminal 3, run the Bank (initiates the token distribution):
   python QuantumTokenBank.py

------------------------------------------------------------
4. TESTING SCENARIOS
------------------------------------------------------------
A. Valid Transaction (Honest Run):
   Run the scripts as described above without changes.
   Bank Output: "SUCCESS: No cheating detected. Money accepted!"

B. Attack Simulation (Tampering):
   To test the security mechanism:
   1. Open 'QuantumTokenMerchant.py'.
   2. Uncomment the line 'qc.x(0)' in the section marked "ATTACK".
   3. Run the protocol again.
   Bank Output: "FAILURE: Cheating detected".