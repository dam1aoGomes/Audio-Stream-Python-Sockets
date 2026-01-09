import socket
import threading
import os
import wave
import time

# Configurações
HOST = '0.0.0.0'
TCP_PORT = 5000
UDP_PORT = 5001
CHUNK = 4096 # Aumentado para maior estabilidade
MUSIC_DIR = "musicas"

# Lista que guarda os sockets dos clients
# que querem entrar na radio
radio_clients = []

# UDP BroadCast para descoberta automatica dos clients
def broadcast_discovery():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        while True:
            s.sendto(b"SERVER_DISCOVERY", ('<broadcast>', UDP_PORT))
            time.sleep(2)

# Stream da radio
def radio_streamer():
    """Thread da rádio com timing ajustado."""
    while True:
        # Pega todas as musicas da pasta /musicas
        files = [f for f in os.listdir(MUSIC_DIR) if f.endswith('.wav')]
        if not files:
            time.sleep(5)
            continue
        
        for music in files:
            wf = wave.open(os.path.join(MUSIC_DIR, music), 'rb')
            print(f"[RADIO] Transmitindo: {music}")
            
            # Cálculo do tempo de espera por chunk
            # Enviamos um tiquinho mais rápido (0.98) para manter os buffers dos clientes cheios
            delay = (CHUNK / wf.getframerate()) * 0.98
            
            # Le apenas uma parte da musica e guarda no data
            data = wf.readframes(CHUNK)
            while data:
                for client in radio_clients[:]:
                    try:
                        # Manda os dados pro cliente
                        client.sendall(data)
                    except:
                        if client in radio_clients: radio_clients.remove(client)
                
                time.sleep(delay)
                data = wf.readframes(CHUNK)
            wf.close()

def handle_client(conn, addr):
    try:
        print(f"[TCP] Nova conexão: {addr}")
        conn.send(b"MENU: 1-Escolher Musica, 2-Ouvir Radio")
        opcao = conn.recv(1024).decode()

        # Lógica para tratamento de cada cliente individualmente
        if opcao == "1":
            # --- MODO UNICAST (On-Demand) ---
            print(f"[UNICAST] Nova conexão: {addr}")
            
            # Lista arquivos na pasta e envia para o cliente escolher
            files = [f for f in os.listdir(MUSIC_DIR) if f.endswith('.wav')]
            conn.send("\n".join(files).encode())
            
            # Recebe o nome do arquivo desejado
            escolha = conn.recv(1024).decode()
            file_path = os.path.join(MUSIC_DIR, escolha)
            
            if os.path.exists(file_path):
                wf = wave.open(file_path, 'rb')
                # Envia o "Header" (metadados): canais, tamanho do sample e taxa de amostragem
                # Isso é essencial para que a placa de som do cliente saiba como tocar os bytes
                conn.send(f"{wf.getnchannels()},{wf.getsampwidth()},{wf.getframerate()}".encode())
                
                # Loop de leitura e envio exclusivo para este cliente
                data = wf.readframes(CHUNK)
                while data:
                    conn.sendall(data) # sendall garante o envio do bloco completo pelo TCP
                    data = wf.readframes(CHUNK)
                wf.close()

        elif opcao == "2":
            # --- MODO BROADCAST SIMULADO (Rádio) ---
            print(f"[RADIO] Nova conexão: {addr}")
            # Envia parâmetros padrão para sincronizar com a thread radio_streamer
            conn.send(b"2,2,44100") 
            # Adiciona o socket deste cliente na lista global de ouvintes
            radio_clients.append(conn)
            # Mantém a conexão aberta. A thread 'radio_streamer' usará este socket.
            # O recv bloqueia aqui para detectar se o cliente desconectar
            while True:
                if not conn.recv(1024): break
    except:
        # Captura erros de conexão (ex: cliente fechou o programa repentinamente)
        pass
    finally:
        # Garante a limpeza: remove da rádio e fecha o socket para liberar recursos
        if conn in radio_clients: radio_clients.remove(conn)
        conn.close()

if __name__ == "__main__":
    # Garante que a pasta de músicas existe para não dar erro de IO
    if not os.path.exists(MUSIC_DIR): os.makedirs(MUSIC_DIR)
    
    # Inicia threads de suporte como "Daemon" (fecham se o programa principal fechar)
    threading.Thread(target=broadcast_discovery, daemon=True).start()
    threading.Thread(target=radio_streamer, daemon=True).start()
    
    # Configuração do Socket de Escuta (TCP)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, TCP_PORT)) # Vincula o servidor ao IP e Porta definidos
        s.listen()               # Coloca o socket em modo de escuta
        print(f"Servidor Online...")
        while True:
            # Aceita novas conexões de clientes
            conn, addr = s.accept()
            # Cria uma thread dedicada para cada cliente não travar o servidor (Concorrência)
            threading.Thread(target=handle_client, args=(conn, addr)).start()