import asyncio
import websockets
from html import escape

clientes_conectados = {}

async def gerenciar_conexao(websocket):
    cliente_ip = str(websocket.remote_address)
    print(f"{cliente_ip} entrou no Chat!")

    clientes_conectados[websocket] = "Anônimo"
    nome_usuario = "Anônimo"

    try:
        async for mensagem in websocket:

            if mensagem.startswith("join:"):
                nome_usuario = escape(mensagem.split("join:", 1)[1].strip())
                
                if not nome_usuario:
                    nome_usuario = "Anônimo"

                clientes_conectados[websocket] = nome_usuario
                
                print(f"{cliente_ip} Escolheu '{nome_usuario}' como nome de usuário.")
                
                alerta_entrada = (f"📢 {nome_usuario} entrou no chat!")
                clientes_ativos = [c for c in clientes_conectados if c is not websocket]

                if clientes_ativos:
                    await asyncio.gather(*(c.send(alerta_entrada) for c in clientes_ativos), return_exceptions=True)
                continue

            # Para evitar html injection em nomes e mensagens
            mensagem_segura = escape(mensagem)

            if nome_usuario == "Anônimo":
                print(f"{cliente_ip}: {mensagem_segura}")
            else:
                print(f"{nome_usuario}{cliente_ip}: {mensagem_segura}")
                
            mensagem_formatada = (f"{nome_usuario}: {mensagem_segura}")

            clientes_ativos = [c for c in clientes_conectados if c is not websocket]

            if clientes_ativos:
                await asyncio.gather(*(c.send(mensagem_formatada) for c in clientes_ativos), return_exceptions=True)

    except (websockets.exceptions.ConnectionClosedOK, websockets.exceptions.ConnectionClosedError):
        pass

    finally:
        if websocket in clientes_conectados:
            nome_usuario = clientes_conectados[websocket]
            del clientes_conectados[websocket]
            print(f"Cliente {nome_usuario} removido.")

            alerta_saida = (f"❌ {nome_usuario} saiu do chat.")

            if clientes_conectados:
                await asyncio.gather(*(c.send(alerta_saida) for c in clientes_conectados),return_exceptions=True)

async def main():
    async with websockets.serve(gerenciar_conexao,"127.0.0.1",8080):
        print("Servidor rodando na porta 8080...")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())