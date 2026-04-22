import discord
import requests
import asyncio

TOKEN = "MTQ5NDE2MDY1NTAxODg4OTM0OA.GEtyyl.B4tuYXRvNjmjR_gFrpJ3zZD5QQM8U0yr1SroFw".strip()

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

# ID do canal onde o painel vai ficar
CHANNEL_ID = 1496220640242569237  # <- TROQUE AQUI

panel_message = None


def get_status():
    try:
        url = "https://flyff.nowds.com.br/api/status"
        response = requests.get(url, timeout=10)
        data = response.json()

        print("DEBUG API:", data)

        status = data.get("status")

        if status is None:
            status = True if response.status_code == 200 else False

        players = (
            data.get("players") or
            data.get("online") or
            data.get("players_online") or
            data.get("onlinePlayers") or
            data.get("data", {}).get("players") or
            data.get("data", {}).get("online") or
            0
        )

        if players == "??":
            players = 0

        return status, players

    except Exception as e:
        print("Erro API:", e)
        return False, 0


def build_embed():
    online, players = get_status()

    status_txt = "🟢 Online" if online else "🔴 Offline"
    cor = 0x00ff00 if online else 0xff0000

    embed = discord.Embed(
        title="📡 FlyFF Brazuca - Status do Servidor",
        description="🔄 Atualização em tempo real do servidor",
        color=cor
    )

    embed.add_field(name="🖥️ Status do Servidor", value=status_txt, inline=True)
    embed.add_field(name="👥 Players Online", value=str(players), inline=True)

    embed.set_footer(text="Painel automático • Atualiza a cada 30s")

    return embed


async def update_panel():
    global panel_message

    await client.wait_until_ready()

    channel = client.get_channel(CHANNEL_ID)

    if channel is None:
        print("❌ Canal não encontrado!")
        return

    # cria mensagem inicial
    panel_message = await channel.send(embed=build_embed())

    while not client.is_closed():
        try:
            await asyncio.sleep(30)  # 🔄 intervalo de atualização

            embed = build_embed()

            await panel_message.edit(embed=embed)

        except Exception as e:
            print("Erro no update:", e)


@client.event
async def on_ready():
    print(f"✅ Bot online como {client.user}")

    client.loop.create_task(update_panel())


client.run(TOKEN)