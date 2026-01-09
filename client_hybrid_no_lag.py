import socket
import pyaudio
import collections

# Configurações de rede (devem ser as mesmas do servidor)
UDP_PORT = 5001
TCP_PORT = 5000
CHUNK = 4096
# Tamanho do buffer de segurança para evitar engasgos na reprodução
# Quantos chunks guardar antes de começar a tocar (20 * 4096 bytes ~= 1.8 segundos de áudio)
INITIAL_BUFFER_SIZE = 20 

def discover_server():
    """Escuta o anúncio do servidor via UDP para obter seu endereço IP."""
    print("Buscando servidor...")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        # Vincula o socket à porta de broadcast
        s.bind(('', UDP_PORT))
        # Recebe a mensagem e extrai o IP do remetente (addr[0])
        _, addr = s.recvfrom(1024)
        return addr[0]

def start_client():
    # 1. Fase de Descoberta e Conexão
    server_ip = discover_server()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((server_ip, TCP_PORT))
        
        # 2. Interação com o Menu do Servidor
        menu = s.recv(1024).decode()
        print(f"\n{menu}")
        opcao = input("Escolha: ")
        s.send(opcao.encode())

        # Lógica para escolha de música (Unicast)
        if opcao == "1":
            lista = s.recv(4096).decode()
            print("\nMusicas:\n" + lista)
            s.send(input("Nome do arquivo: ").encode())
        
        # 3. Configuração do Hardware de Áudio
        # Recebe os parâmetros (canais, bytes por sample, frequência) do servidor
        params = s.recv(1024).decode().split(',')
        p = pyaudio.PyAudio()
        
        # Abre o fluxo de saída da placa de som com as configs recebidas
        stream = p.open(format=p.get_format_from_width(int(params[1])),
                        channels=int(params[0]),
                        rate=int(params[2]),
                        output=True)

        # 4. Gerenciamento do Jitter Buffer
        # Usamos deque (double-ended queue) por ser uma fila otimizada para memória
        audio_buffer = collections.deque()
        
        print(f"-- Enchendo buffer (Aguarde {INITIAL_BUFFER_SIZE} pacotes) --")
        
        try:
            buffering = True # Estado inicial: acumulando dados
            while True:
                # Recebe os bytes de áudio vindos do servidor via TCP
                data = s.recv(CHUNK * 4) 
                if not data: break
                
                # Adiciona o novo pacote ao final da fila (buffer)
                audio_buffer.append(data)
                
                # Condição para iniciar a música: ter pacotes suficientes para cobrir atrasos de rede
                if buffering and len(audio_buffer) >= INITIAL_BUFFER_SIZE:
                    buffering = False
                    print("-- Reproduzindo! --")
                
                # Se não estiver em modo de carga, retira o pacote mais antigo e toca
                if not buffering:
                    if len(audio_buffer) > 0:
                        # Retira da esquerda (primeiro a entrar, primeiro a sair)
                        stream.write(audio_buffer.popleft())
                    else:
                        # Caso a rede falhe e o buffer esvazie, o player pausa e recarrega
                        print("\n[!] Rede lenta... Recarregando buffer...")
                        buffering = True

        except KeyboardInterrupt:
            print("\nFinalizado.")
        finally:
            # 5. Finalização e limpeza de recursos
            stream.stop_stream()
            stream.close()
            p.terminate()

if __name__ == "__main__":
    start_client()