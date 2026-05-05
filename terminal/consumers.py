import json
import paramiko
import threading
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer

class SSHConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # 1. Prindem loop-ul curent (cel principal)
        self.loop = asyncio.get_running_loop()
        
        session = self.scope.get("session")
        creds = session.get("ssh_creds") if session else None

        if not creds:
            await self.accept()
            await self.send(text_data="\r\nEroare: Sesiunea a expirat. Reîncearcă login-ul.\r\n")
            await self.close()
            return

        await self.accept()
        
        self.ssh_client = paramiko.SSHClient()
        self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            self.ssh_client.connect(
                hostname=creds['ip'], 
                username=creds['username'], 
                password=creds['password'],
                timeout=10
            )
            self.channel = self.ssh_client.invoke_shell(term='xterm-256color')
            
            # 2. Trimitem loop-ul către thread-ul de citire
            threading.Thread(target=self.ssh_to_ws, daemon=True).start()
            
        except Exception as e:
            await self.send(text_data=f"\r\nConexiune eșuată: {str(e)}\r\n")
            await self.close()

    def ssh_to_ws(self):
        while True:
            try:
                if self.channel.recv_ready():
                    data = self.channel.recv(1024).decode('utf-8', errors='ignore')
                    # 3. Folosim loop-ul salvat pentru a trimite datele în siguranță
                    asyncio.run_coroutine_threadsafe(self.send(text_data=data), self.loop)
                
                if self.channel.exit_status_ready():
                    break
            except:
                break

    async def receive(self, text_data):
        # Trimitem input-ul de la tastatură către SSH
        if hasattr(self, 'channel'):
            self.channel.send(text_data)

    async def disconnect(self, close_code):
        if hasattr(self, 'ssh_client'):
            self.ssh_client.close()