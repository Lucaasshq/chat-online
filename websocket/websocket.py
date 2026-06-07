import asyncio
import websockets
from websockets.http import Headers


clientes_conectados = {}

async def gerenciar_conexao(websocket):
    cliente_ip = str(websocket.remote_address)
    print(f"Nova tentativa de conexão vinda de: {cliente_ip}")
    
    # Adicionamos a conexão ao dicionário com um nome temporário até ele se identificar
    clientes_conectados[websocket] = "Anônimo"
    nome_usuario = "Anônimo"
    
    try:
        async for mensagem in websocket:
            # 1. Trata a PRIMEIRA mensagem que deve ser o nome (ex: "join:Lucas")
            if mensagem.startswith("join:"):
                nome_usuario = mensagem.split("join:")[1].strip()
                clientes_conectados[websocket] = nome_usuario
                print(f"[{cliente_ip}] Identificou-se como: {nome_usuario}")
                
                # Avisa a todos os outros usuários que este jogador entrou
                alerta_entrada = f"📢 {nome_usuario} entrou no chat!"
                clientes_ativos = [c for c in clientes_conectados if c is not websocket]
                if clientes_ativos:
                    await asyncio.gather(*(c.send(alerta_entrada) for c in clientes_ativos), return_exceptions=True)
                continue # Pula para a próxima mensagem sem replicar o comando "join:"
                
            # 2. Trata as mensagens normais de conversa
            print(f"[{nome_usuario}]: {mensagem}")
            
            # Formatamos a resposta com o nome do remetente
            mensagem_formatada = f"<b>{nome_usuario}:</b> {mensagem}"
            
            # Filtramos todos os OUTROS clientes para receberem o Broadcast
            clientes_ativos = [c for c in clientes_conectados if c is not websocket]
            
            if clientes_ativos:
                await asyncio.gather(
                    *(c.send(mensagem_formatada) for c in clientes_ativos),
                    return_exceptions=True
                )
            
    except (websockets.exceptions.ConnectionClosedOK, websockets.exceptions.ConnectionClosedError):
        pass
    finally:
        # Quando o usuário desconecta, removemos do dicionário e avisamos o chat
        if websocket in clientes_conectados:
            nome_usuario = clientes_conectados[websocket]
            del clientes_conectados[websocket]
            print(f"Cliente {nome_usuario} removido.")
            
            # Avisa os restantes sobre a saída
            alerta_saida = f"❌ {nome_usuario} saiu do chat."
            if clientes_conectados:
                await asyncio.gather(*(c.send(alerta_saida) for c in clientes_conectados), return_exceptions=True)

def interceptar_requisicao(connection, request):
    if hasattr(request, 'headers'):
        request.headers["ngrok-skip-browser-warning"] = "true"
    return None

async def main():
    async with websockets.serve(gerenciar_conexao, "127.0.0.1", 8080, process_request=interceptar_requisicao):
        print("Servidor de Chat com Nomes rodando na porta 8080...")
        await asyncio.Future()  

if __name__ == "__main__":
    asyncio.run(main())