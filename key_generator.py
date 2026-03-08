import json
from crypto_utils import PQCSimulator

def generate_keys():
    print("Generating Post-Quantum Cryptography simulated keys...")
    keys = PQCSimulator.generate_keypair()
    
    with open("keys.json", "w") as f:
        json.dump(keys, f, indent=4)
        
    print("Keys successfully generated and saved to keys.json.")
    print(f"Public Key  (Drone): {keys['public_key'][:30]}...")
    print(f"Private Key (GCS):   {keys['private_key'][:30]}...")
    print("\nNote: Keep the private key secure on the GCS. The drone only needs the public key.")

if __name__ == "__main__":
    generate_keys()
