# Streaming de Áudio via Sockets (Python)

Este projeto consiste em um sistema de streaming de áudio distribuído para rede local, desenvolvido como trabalho final da disciplina de **Redes de Computadores**. O sistema utiliza sockets TCP e UDP para implementar descoberta automática de servidores e dois modos de transmissão: **Unicast (On-Demand)** e **Simulação de Broadcast (Rádio Live)**.

## 🚀 Funcionalidades

* **Service Discovery:** O cliente localiza o servidor na rede automaticamente via **UDP Broadcast**, eliminando a necessidade de digitar IPs manualmente.
* **Modo Unicast (Opção 1):** O cliente escolhe uma música específica do servidor e inicia uma transmissão individual.
* **Modo Rádio Live (Opção 2):** O servidor transmite uma playlist contínua. Todos os clientes conectados ouvem a mesma música em sincronia (mesmo ponto da transmissão).
* **Jitter Buffer:** Implementação de uma fila de retenção no cliente para mitigar variações de atraso na rede e evitar engasgos no áudio.

## 🛠️ Tecnologias e Versões

* **Linguagem:** Python (Versão testada: **3.13.5**)
* **Protocolos:** TCP (Streaming) e UDP (Discovery)
* **Bibliotecas Principais:** * `socket`: Comunicação de rede.
* `threading`: Processamento concorrente de múltiplos clientes.
* `pyaudio`: Interface com o hardware de áudio.



## 📋 Pré-requisitos

Antes de iniciar, você precisa ter o `PyAudio` instalado. No Windows/Linux, execute:

```bash
pip install pyaudio

```

## 📂 Estrutura de Pastas

```text
/projeto-streaming
│-- server.py        # Código do Servidor
│-- client.py        # Código do Cliente
└── /musicas         # Pasta contendo arquivos .wav

```

*Certifique-se de que as músicas estejam no formato **.wav**.*

---

## 🚦 Como Iniciar

### 1. Preparar o Servidor

Certifique-se de que o computador servidor e os clientes estejam na mesma rede Wi-Fi ou Ethernet.

1. Coloque seus arquivos `.wav` na pasta `musicas`.
2. Execute o servidor:
```bash
python server.py

```



### 2. Iniciar o Cliente

Em outra máquina (ou na mesma para testes locais):

1. Execute o cliente:
```bash
python client.py

```


2. O cliente encontrará o IP do servidor automaticamente. Escolha a opção desejada no menu e aproveite o som!

---

## 📡 Detalhes Técnicos (Para Documentação)

| Recurso | Descrição |
| --- | --- |
| **Portas** | TCP: 5000 |
| **Chunk Size** | 4096 bytes (Equilíbrio entre latência e estabilidade) |
| **Buffering** | 20 pacotes iniciais (~1.8s de áudio) para proteção contra Jitter |
| **Concurrency** | Threads independentes para Discovery, Radio e cada Cliente TCP |
