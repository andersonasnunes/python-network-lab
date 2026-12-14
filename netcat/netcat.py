
import argparse
import socket
import sys
import textwrap
import threading


class NetCat:

    def __init__(self, args, buffer=None):
        # Armazena os argumentos recebidos pelo terminal
        self.args = args

        # Armazena os dados iniciais que serão enviados
        self.buffer = buffer

        # Cria um socket utilizando IPv4 e TCP
        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        # Permite reutilizar o endereço local
        self.socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

    def run(self):
        # Define se o programa será servidor ou cliente
        if self.args.listen:
            self.listen()
        else:
            self.send()

    # -----------------------------------------
    # MODO CLIENTE
    # -----------------------------------------

    def send(self):

        try:
            # Conecta ao servidor
            self.socket.connect(
                (self.args.target, self.args.port)
            )

            print(
                f"[+] Conectado a "
                f"{self.args.target}:{self.args.port}"
            )

            # Envia os dados iniciais, caso existam
            if self.buffer:
                self.socket.sendall(self.buffer)

            # Recebe e envia mensagens
            while True:

                data = self.socket.recv(4096)

                # Verifica se o servidor encerrou a conexão
                if not data:
                    print("\n[!] Servidor desconectado.")
                    break

                print(data.decode(errors="replace"), end="")

                # Solicita uma mensagem ao usuário
                message = input("> ")

                # Envia a mensagem ao servidor
                self.socket.sendall(
                    (message + "\n").encode()
                )

        except KeyboardInterrupt:
            print("\n[!] Interrompido pelo usuário.")

        except ConnectionRefusedError:
            print("[!] Conexão recusada pelo servidor.")

        except OSError as error:
            print(f"[!] Erro de comunicação: {error}")

        finally:
            self.socket.close()

    # -----------------------------------------
    # MODO SERVIDOR
    # -----------------------------------------

    def listen(self):

        try:
            # Associa o socket ao IP e à porta locais
            self.socket.bind(
                (self.args.target, self.args.port)
            )

            # Coloca o socket em modo de escuta
            self.socket.listen(5)

            print(
                f"[+] Servidor aguardando conexões "
                f"em {self.args.target}:{self.args.port}"
            )

            while True:

                # Aguarda um cliente conectar
                client_socket, client_address = (
                    self.socket.accept()
                )

                print(
                    f"\n[+] Cliente conectado: "
                    f"{client_address}"
                )

                # Cria uma thread para atender o cliente
                client_thread = threading.Thread(
                    target=self.handle,
                    args=(client_socket, client_address),
                    daemon=True
                )

                client_thread.start()

        except KeyboardInterrupt:
            print("\n[!] Servidor encerrado pelo usuário.")

        except OSError as error:
            print(f"[!] Erro no servidor: {error}")

        finally:
            self.socket.close()

    # -----------------------------------------
    # TRATAMENTO DO CLIENTE
    # -----------------------------------------

    def handle(self, client_socket, client_address):

        try:
            while True:

                # Recebe dados enviados pelo cliente
                data = client_socket.recv(4096)

                # Verifica se o cliente desconectou
                if not data:
                    break

                message = data.decode(errors="replace")

                print(
                    f"[{client_address}] {message}",
                    end=""
                )

                # Solicita uma resposta pelo terminal
                response = input(
                    f"Resposta para {client_address}: "
                )

                # Envia a resposta ao cliente
                client_socket.sendall(
                    (response + "\n").encode()
                )

        except (ConnectionError, OSError) as error:
            print(
                f"\n[!] Conexão encerrada: {error}"
            )

        finally:
            client_socket.close()

            print(
                f"\n[-] Cliente desconectado: "
                f"{client_address}"
            )


# =============================================
# INICIALIZAÇÃO DO PROGRAMA
# =============================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="BHP Net Tool - Comunicação TCP",

        formatter_class=argparse.RawDescriptionHelpFormatter,

        epilog=textwrap.dedent("""
        Exemplos:

        Iniciar servidor:
        python netcat.py -t 0.0.0.0 -p 5555 -l

        Conectar ao servidor:
        python netcat.py -t 127.0.0.1 -p 5555

        Enviar texto:
        echo "ABC" | python netcat.py -t 127.0.0.1 -p 5555
        """)
    )

    # Argumentos da linha de comando

    parser.add_argument(
        "-c", "--command",
        action="store_true",
        help="Opção reservada para shell de comando"
    )

    parser.add_argument(
        "-e", "--execute",
        help="Opção reservada para execução de comando"
    )

    parser.add_argument(
        "-l", "--listen",
        action="store_true",
        help="Ativar modo servidor"
    )

    parser.add_argument(
        "-p", "--port",
        type=int,
        default=5555,
        help="Porta de comunicação"
    )

    parser.add_argument(
        "-t", "--target",
        default="127.0.0.1",
        help="Endereço IP de destino ou endereço local"
    )

    parser.add_argument(
        "-u", "--upload",
        help="Opção reservada para transferência de arquivos"
    )

    # Interpreta os argumentos informados
    args = parser.parse_args()

    # Lê a entrada padrão somente no modo cliente
    if args.listen:
        buffer = None
    else:
        if sys.stdin.isatty():
            buffer = None
        else:
            buffer = sys.stdin.read().encode()

    # Cria o objeto NetCat
    nc = NetCat(args, buffer)

    # Executa o programa
    nc.run()
