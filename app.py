import json
import time
import hashlib
import uuid
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from crypto_utils import PQCSimulator

app = Flask(__name__)

# --- In-memory state ---
activity_log = []
drone_status = {
    "online": True,
    "commands_executed": 0,
    "attacks_blocked": 0,
    "last_command": None,
    "uptime_start": datetime.now().isoformat()
}

# Load keys
try:
    with open("keys.json", "r") as f:
        keys = json.load(f)
        PUBLIC_KEY = keys["public_key"]
        PRIVATE_KEY = keys["private_key"]
except FileNotFoundError:
    print("[!] keys.json not found. Generating new keys...")
    keys = PQCSimulator.generate_keypair()
    with open("keys.json", "w") as f:
        json.dump(keys, f, indent=4)
    PUBLIC_KEY = keys["public_key"]
    PRIVATE_KEY = keys["private_key"]


def add_log_entry(source, action, target, signature_preview, verified, full_signature=""):
    """Add an entry to the activity log."""
    entry = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "source": source,
        "action": action,
        "target": target,
        "signature_preview": signature_preview,
        "full_signature": full_signature,
        "verified": verified
    }
    activity_log.insert(0, entry)
    # Keep only last 50 entries
    if len(activity_log) > 50:
        activity_log.pop()
    return entry


# --- Routes ---

@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/status")
def get_status():
    return jsonify({
        "drone": drone_status,
        "public_key": PUBLIC_KEY,
        "algorithm": "CRYSTALS-Dilithium (Simulated)"
    })


@app.route("/api/logs")
def get_logs():
    return jsonify(activity_log)


@app.route("/api/send-command", methods=["POST"])
def send_command():
    """Simulate GCS sending a signed command to the drone."""
    data = request.json
    action = data.get("action", "UNKNOWN")
    target = data.get("target", "N/A")

    command = {"action": action, "target": target}

    # Sign the command with the private key (GCS has it)
    signature = PQCSimulator.sign_message(PRIVATE_KEY, command)

    # Verify on the drone side (drone only has public key)
    is_valid = PQCSimulator.verify_signature(PUBLIC_KEY, command, signature)

    if is_valid:
        drone_status["commands_executed"] += 1
        drone_status["last_command"] = action

    entry = add_log_entry(
        source="GCS",
        action=action,
        target=target,
        signature_preview=signature[:50] + "...",
        verified=is_valid,
        full_signature=signature
    )

    return jsonify({
        "success": True,
        "verified": is_valid,
        "entry": entry
    })


@app.route("/api/hack-attempt", methods=["POST"])
def hack_attempt():
    """Simulate a hacker trying to send a forged command."""
    data = request.json
    action = data.get("action", "CRASH")
    target = data.get("target", "GROUND")

    command = {"action": action, "target": target}

    # The hacker does NOT have the private key — forges a fake signature
    fake_string = str(command) + "FAKE_PRIVATE_KEY_" + uuid.uuid4().hex[:8]
    fake_base_hash = hashlib.sha512(fake_string.encode()).hexdigest()
    fake_signature = f"PQC-SIG-DILITHIUM::[{fake_base_hash}FORGED_GARBAGE_DATA]"

    # Drone verifies — should FAIL
    is_valid = PQCSimulator.verify_signature(PUBLIC_KEY, command, fake_signature)

    if not is_valid:
        drone_status["attacks_blocked"] += 1

    entry = add_log_entry(
        source="HACKER",
        action=action,
        target=target,
        signature_preview=fake_signature[:50] + "...",
        verified=is_valid,
        full_signature=fake_signature
    )

    return jsonify({
        "success": True,
        "verified": is_valid,
        "entry": entry
    })


@app.route("/api/reset", methods=["POST"])
def reset_logs():
    """Reset all logs and counters."""
    global activity_log
    activity_log = []
    drone_status["commands_executed"] = 0
    drone_status["attacks_blocked"] = 0
    drone_status["last_command"] = None
    return jsonify({"success": True})


if __name__ == "__main__":
    print("\n[*] RESCUE-SAFE Dashboard starting...")
    print("    Open http://127.0.0.1:5001 in your browser\n")
    app.run(host="127.0.0.1", port=5001, debug=True)
