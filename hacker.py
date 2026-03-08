import socket
import json
import time
import hashlib
from colorama import init, Fore, Style

# Initialize colorama for Windows terminal colors
init()

# --- RESCUE-SAFE: The Adversary (Hacker) ---
# This script simulates a malicious actor trying to hijack the drone.
# It DOES NOT have the Drone's PQC Private Key.

HOST = '127.0.0.1'
PORT = 5000

def start_hacker():
    print(Fore.MAGENTA + "========================================")
    print(" RESUCE-SAFE: ADVERSARY (HACKER) STARTED")
    print("========================================" + Style.RESET_ALL)
    
    print("\n[!] Initializing spoofing attack on drone swarm...")
    time.sleep(1)
    
    # 1. Craft a Malicious Command
    malicious_command = {"action": "CRASH", "target": "GROUND"}
    
    # 2. Attempt to Forge a Signature
    # The hacker doesn't have the private key, so they either try to guess 
    # the signature math, send garbage, or use standard (weak) crypto.
    
    # Let's try sending a fake PQC signature.
    fake_string = str(malicious_command) + "FAKE_PRIVATE_KEY_123"
    fake_base_hash = hashlib.sha512(fake_string.encode()).hexdigest()
    fake_signature = f"PQC-SIG-DILITHIUM::[{fake_base_hash}GARBAGE_DATA_12345]"
    
    payload = {
        "command": malicious_command,
        "signature": fake_signature
    }
    
    print(Fore.MAGENTA + f"[-] Forging payload: {malicious_command['action']}" + Style.RESET_ALL)
    print(Fore.MAGENTA + f"[-] Attaching FAKE Post-Quantum Signature..." + Style.RESET_ALL)
    time.sleep(1)
    
    # 3. Transmit the Spoofed Command
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            print(Fore.MAGENTA + "[*] Sending malicious packet to Drone on port 5000..." + Style.RESET_ALL)
            s.sendall(json.dumps(payload).encode('utf-8'))
            
            # 4. Wait for the result
            response = s.recv(1024)
            print(f"\nResponse from Drone: {response.decode()}")
            
    except ConnectionRefusedError:
        print(Fore.RED + "[!] Could not connect to Drone. Is it online?" + Style.RESET_ALL)

if __name__ == "__main__":
    start_hacker()
