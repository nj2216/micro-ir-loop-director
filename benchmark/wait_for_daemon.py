import socket
import time
import sys

SOCK_PATH = "/tmp/laya_oracle.sock"

def wait_until_ready(timeout=30):
    start = time.time()
    print("[*] Waiting for MicroIRLoopDirector daemon to finish loading weights and bind socket...", end="", flush=True)
    while time.time() - start < timeout:
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.connect(SOCK_PATH)
            s.close()
            print(" [READY!]")
            return True
        except (socket.error, FileNotFoundError):
            time.sleep(0.5)
            print(".", end="", flush=True)
    print("\n[!] Error: Timed out waiting for MicroIRLoopDirector daemon.")
    return False

if __name__ == "__main__":
    if not wait_until_ready():
        sys.exit(1)
