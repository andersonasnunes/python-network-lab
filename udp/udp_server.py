
import socket

# Configurações do servidor
IP = "0.0.0.0"
PORT = 9997

# Cria o socket UDP
server = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

try:
    # Associa o socket ao IP e à porta
    server.bind((IP, PORT))

    print(f"[*] Servidor UDP ouvindo em {IP}:{PORT}")

    while True:

        # Recebe dados e endereço do cliente
        data, address = server.recvfrom(4096)

        message = data.decode(
            "utf-8",
            errors="replace"
        )

        print(f"[*] Recebido de {address}: {message}")

        # Prepara resposta
        response = "ACK UDP: mensagem recebida"

        # Envia resposta ao cliente
        server.sendto(
            response.encode("utf-8"),
            address
        )

except KeyboardInterrupt:
    print("\n[*] Servidor UDP encerrado")

except OSError as error:
    print(f"[!] Erro no servidor: {error}")

finally:
    server.close()
