import os

# Hosts
VICTIM_IP = os.getenv("VICTIM_IP", "192.168.64.5")
KALI_BOX_IP = os.getenv("KALI_BOX_IP", "192.168.64.4")

# Resources
REPO_URL = "https://raw.githubusercontent.com/javjosh/c2_project"

# Listener
LISTENER_PORT = 443
