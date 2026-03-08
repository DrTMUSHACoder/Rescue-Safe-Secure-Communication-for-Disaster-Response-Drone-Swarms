import socket
import json
import time
from colorama import init, Fore, Style
from crypto_utils import PQCSimulator

# Initialize colorama for Windows terminal colors
init()

# --- RESCUE-SAFE: Ground Control Station (GCS) ---
# This script acts as the authorized Operator.
# It holds the Private Key and must sign commands before sending.

HOST = '127.0.0.1'
PORT = 5000

def start_gcs():
    print(Fore.BLUE + "========================================")
    print("RESUCE-SAFE: GROUND CONTROL STATION (GCS)")
    print("========================================" + Style.RESET_ALL)
    
    # 1. Load the Private Key
    try:
        with open("keys.json", "r") as f:
            keys = json.load(f)
            private_key = keys.get("private_key")
            print(Fore.YELLOW + "[*] Authorized PQC Private Key Loaded." + Style.RESET_ALL)
    except FileNotFoundError:
        print(Fore.RED + "[!] ERROR: keys.json not found! Run key_generator.py first." + Style.RESET_ALL)
        return

    while True:
        print("\nAvailable Commands:")
        print("1. DEPLOY_MEDICAL_KIT (Target: Sector 7G)")
        print("2. SEARCH_FOR_SURVIVORS (Target: Zone A)")
        print("3. RETURN_TO_BASE (Target: HQ)")
        print("q. Quit")
        
        choice = input(Fore.WHITE + "Select Command to send: " + Style.RESET_ALL)
        
        if choice.lower() == 'q':
            break
            
        command = {}
        if choice == '1':
            command = {"action": "DEPLOY_MEDICAL_KIT", "target": "Sector 7G"}
        elif choice == '2':
            command = {"action": "SEARCH_FOR_SURVIVORS", "target": "Zone A"}
        elif choice == '3':
            command = {"action": "RETURN_TO_BASE", "target": "HQ"}
        else:
            print("Invalid choice.")
            continue
            
        print(Fore.CYAN + "[-] Signing command with PQC Algorithm (Dilithium)..." + Style.RESET_ALL)
        time.sleep(0.5)
        
        # 2. SIGN THE COMMAND
        signature = PQCSimulator.sign_message(private_key, command)
        
        payload = {
            "command": command,
            "signature": signature
        }
        
        # 3. SEND TO DRONE
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((HOST, PORT))
                s.sendall(json.dumps(payload).encode('utf-8'))
                response = s.recv(1024)
                
                if b"OK" in response:
                    print(Fore.GREEN + f"[+] Drone acknowledged: {response.decode()}" + Style.RESET_ALL)
                else:
                    print(Fore.RED + f"[!] Drone rejected: {response.decode()}" + Style.RESET_ALL)
                    
        except ConnectionRefusedError:
            print(Fore.RED + "[!] Could not connect to Drone. Is drone.py running?" + Style.RESET_ALL)

if __name__ == "__main__":
    start_gcs()
