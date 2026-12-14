import socket

target_host = "127.0.0.1"
target_port = 9999

# Criar um objeto socket
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Conectar cliente
client.connect((target_host, target_port))

# Enviar alguns dados
client.send("Olá servidor TCP!".encode("utf-8"))

# Receber alguns dados
response = client.recv(4096)

print(response.decode())
client.close()