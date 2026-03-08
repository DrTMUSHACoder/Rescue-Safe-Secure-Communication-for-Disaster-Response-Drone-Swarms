import socket
import json
import time
from colorama import init, Fore, Style
from crypto_utils import PQCSimulator

# Initialize colorama for Windows terminal colors
init()

# --- RESCUE-SAFE: Drone Node Simulator ---
# This script acts as the "Drone" in the field.
# It listens for incoming commands from the GCS.
# It possesses ONLY the Public Key to verify commands.

HOST = '127.0.0.1'  # Localhost
PORT = 5000         # Port to listen on

def start_drone():
    print(Fore.CYAN + "========================================")
    print("    RESCUE-SAFE: DRONE NODE STARTED     ")
    print("========================================" + Style.RESET_ALL)
    
    # 1. Load the Pre-Shared Public Key
    try:
        with open("keys.json", "r") as f:
            keys = json.load(f)
            public_key = keys.get("public_key")
            print(Fore.YELLOW + "[*] PQC Public Key Loaded." + Style.RESET_ALL)
    except FileNotFoundError:
        print(Fore.RED + "[!] ERROR: keys.json not found! Run key_generator.py first." + Style.RESET_ALL)
        return

    # 2. Start the Server Socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(Fore.CYAN + f"[*] Listening for incoming commands on {HOST}:{PORT}..." + Style.RESET_ALL)
        
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"\n[*] Connection from {addr}")
                data = conn.recv(4096)
                if not data:
                    continue
                
                try:
                    payload = json.loads(data.decode('utf-8'))
                    command = payload.get("command")
                    signature = payload.get("signature")
                    
                    print(Fore.WHITE + f"[*] Received Payload: {command['action']}" + Style.RESET_ALL)
                    print(Fore.WHITE + f"[-] Checking PQC Signature..." + Style.RESET_ALL)
                    time.sleep(0.5) # Simulate processing delay
                    
                    # 3. VERIFY THE SIGNATURE
                    is_valid = PQCSimulator.verify_signature(public_key, command, signature)
                    
                    if is_valid:
                        print(Fore.GREEN + Style.BRIGHT + f"[SUCCESS] PQC Signature Verified!" + Style.RESET_ALL)
                        print(Fore.GREEN + f"          Executing Command: {command['action']} at {command.get('target', 'N/A')}" + Style.RESET_ALL)
                        
                        # Send confirmation back
                        conn.sendall(b"OK: Executed.")
                        
                    else:
                        print(Fore.RED + Style.BRIGHT + f"[CRITICAL WARNING] INVALID PQC SIGNATURE DETECTED!" + Style.RESET_ALL)
                        print(Fore.RED + f"                   Command REJECTED. Potential spoofing attack." + Style.RESET_ALL)
                        
                        # Send rejection back
                        conn.sendall(b"ERROR: Invalid Signature.")
                        
                except json.JSONDecodeError:
                    print(Fore.RED + "[!] Received malformed data." + Style.RESET_ALL)

if __name__ == "__main__":
    start_drone()
