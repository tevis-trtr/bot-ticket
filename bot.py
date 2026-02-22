import discord
from discord.ext import commands
from discord import app_commands
import json
import os
import asyncio
from datetime import datetime, timezone, timedelta

# ══════════════════════════════════════════════════════════
#   🔑 TOKEN
# ══════════════════════════════════════════════════════════
TOKEN = os.environ.get("DISCORD_TOKEN")

# ══════════════════════════════════════════════════════════
#   🔐 SEGURANÇA
# ══════════════════════════════════════════════════════════
BOT_OWNER_ID   = 0               # Preenchido automaticamente no on_ready
SENHA_REGISTRO = "registertevisbot"
SENHA_OWNER    = "tevis2010"
SERVIDOR_OBRIG = "https://discord.gg/virexstore"

DB_PATH = "ticket_config.json"

# ─── Banco de dados JSON ───────────────────────────────────
def load_db():
    if not os.path.exists(DB_PATH):
        return {}
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_config(guild_id):
    db = load_db()
    return db.get(str(guild_id), {})

def set_config(guild_id, config):
    db = load_db()
    gid = str(guild_id)
    db[gid] = {**db.get(gid, {}), **config}
    save_db(db)

def delete_ticket(channel_id):
    db = load_db()
    if "tickets" in db:
        db["tickets"].pop(str(channel_id), None)
    save_db(db)

def save_ticket(channel_id, owner_id, guild_id):
    db = load_db()
    if "tickets" not in db:
        db["tickets"] = {}
    db["tickets"][str(channel_id)] = {
        "owner_id": str(owner_id),
        "guild_id": str(guild_id),
        "last_message": datetime.now(timezone.utc).isoformat(),
        "warned": False,
    }
    save_db(db)

def update_last_message(channel_id):
    db = load_db()
    if "tickets" in db and str(channel_id) in db["tickets"]:
        db["tickets"][str(channel_id)]["last_message"] = datetime.now(timezone.utc).isoformat()
        db["tickets"][str(channel_id)]["warned"] = False
        save_db(db)

def guild_registrada(guild_id: int) -> bool:
    db = load_db()
    return db.get("guilds_registradas", {}).get(str(guild_id), False)

def registrar_guild(guild_id: int):
    db = load_db()
    if "guilds_registradas" not in db:
        db["guilds_registradas"] = {}
    db["guilds_registradas"][str(guild_id)] = True
    save_db(db)

# ─── Intents & Bot ────────────────────────────────────────
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

def is_admin_or_owner(interaction: discord.Interaction) -> bool:
    member = interaction.user
    guild  = interaction.guild
    return member.id == guild.owner_id or member.guild_permissions.administrator

# ══════════════════════════════════════════════════════════
#   MODAIS
# ══════════════════════════════════════════════════════════

class EmbedModal(discord.ui.Modal, title="Configurar Embed do Ticket"):
    embed_title = discord.ui.TextInput(label="Título do Embed", placeholder="ex: 🎫 Abra um Ticket", required=True)
    embed_desc  = discord.ui.TextInput(label="Descrição", style=discord.TextStyle.paragraph, placeholder="ex: Clique abaixo para abrir seu ticket.", required=True)
    embed_color = discord.ui.TextInput(label="Cor (hex, ex: 5865F2)", placeholder="5865F2", required=False)
    embed_image = discord.ui.TextInput(label="URL da Imagem (opcional)", required=False)

    async def on_submit(self, interaction: discord.Interaction):
        set_config(interaction.guild_id, {
            "embed_title": str(self.embed_title),
            "embed_desc":  str(self.embed_desc),
            "embed_color": str(self.embed_color) or "5865F2",
            "embed_image": str(self.embed_image) or None,
        })
        await interaction.response.send_message("✅ **Embed configurado!** Clique em 🚀 Publicar para enviar o painel.", ephemeral=True)


class ButtonModal(discord.ui.Modal, title="Configurar Botão de Ticket"):
    btn_label = discord.ui.TextInput(label="Nome do Botão", placeholder="ex: Abrir Ticket", required=True)
    btn_emoji = discord.ui.TextInput(label="Emoji do Botão", placeholder="ex: 🎫", required=False)

    async def on_submit(self, interaction: discord.Interaction):
        set_config(interaction.guild_id, {
            "btn_label": str(self.btn_label),
            "btn_emoji": str(self.btn_emoji) or "🎫",
        })
        await interaction.response.send_message("✅ **Botão configurado!**", ephemeral=True)


class ChannelModal(discord.ui.Modal, title="Configurar Categoria dos Tickets"):
    category_id = discord.ui.TextInput(label="ID da Categoria onde abrir tickets", placeholder="ex: 123456789012345678", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        cat = interaction.guild.get_channel(int(str(self.category_id)))
        if not cat or not isinstance(cat, discord.CategoryChannel):
            return await interaction.response.send_message("❌ Categoria não encontrada. Verifique o ID.", ephemeral=True)
        set_config(interaction.guild_id, {"category_id": str(self.category_id)})
        await interaction.response.send_message(f"✅ **Categoria configurada:** {cat.name}", ephemeral=True)


class PublishModal(discord.ui.Modal, title="Publicar Painel de Tickets"):
    publish_channel_id = discord.ui.TextInput(label="ID do Canal para enviar o painel", placeholder="ex: 123456789012345678", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        channel = interaction.guild.get_channel(int(str(self.publish_channel_id)))
        if not channel:
            return await interaction.response.send_message("❌ Canal não encontrado.", ephemeral=True)
        config = get_config(interaction.guild_id)
        try:
            color = discord.Color(int(config.get("embed_color", "5865F2").lstrip("#"), 16))
        except Exception:
            color = discord.Color.blurple()
        embed = discord.Embed(
            title=config.get("embed_title", "🎫 Suporte"),
            description=config.get("embed_desc", "Clique no botão abaixo para abrir um ticket."),
            color=color,
        )
        image = config.get("embed_image")
        if image:
            embed.set_image(url=image)
        await channel.send(embed=embed, view=OpenTicketView())
        await interaction.response.send_message(f"✅ **Painel publicado em** {channel.mention}!", ephemeral=True)


class RenameModal(discord.ui.Modal, title="Renomear Ticket"):
    new_name = discord.ui.TextInput(label="Novo nome do canal", placeholder="ex: ticket-venda-premium", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        name = str(self.new_name).lower().replace(" ", "-")
        await interaction.channel.edit(name=name)
        await interaction.response.send_message(f"✅ Ticket renomeado para **{name}**")


class AddMemberModal(discord.ui.Modal, title="Adicionar Membro ao Ticket"):
    member_id = discord.ui.TextInput(label="ID do membro a adicionar", placeholder="ex: 123456789012345678", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            member = await interaction.guild.fetch_member(int(str(self.member_id)))
        except Exception:
            return await interaction.response.send_message("❌ Membro não encontrado.", ephemeral=True)
        await interaction.channel.set_permissions(member, view_channel=True, send_messages=True, read_message_history=True)
        await interaction.response.send_message(f"✅ **{member.display_name}** foi adicionado ao ticket!")


class RegistroModal(discord.ui.Modal, title="🔐 Registrar Servidor"):
    senha_input = discord.ui.TextInput(label="Senha de ativação", placeholder="Digite a senha fornecida pelo dono do bot", required=True, style=discord.TextStyle.short)

    async def on_submit(self, interaction: discord.Interaction):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        if str(self.senha_input).strip() != SENHA_REGISTRO:
            return await interaction.response.send_message("❌ **Senha incorreta!**\nVerifique a senha e tente novamente.", ephemeral=True)
        registrar_guild(interaction.guild_id)
        embed = discord.Embed(
            title="✅ Servidor Registrado!",
            description=f"**{interaction.guild.name}** foi ativado com sucesso!\n\nAgora você pode usar `/setupticket` para configurar o sistema de tickets.",
            color=discord.Color.green(),
        )
        embed.set_footer(text="Ticket Bot • Ativado")
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ══════════════════════════════════════════════════════════
#   VIEWS
# ══════════════════════════════════════════════════════════

class SetupView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📋 Embed", style=discord.ButtonStyle.primary, custom_id="cfg_embed")
    async def cfg_embed(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        await interaction.response.send_modal(EmbedModal())

    @discord.ui.button(label="🔘 Botão", style=discord.ButtonStyle.primary, custom_id="cfg_button")
    async def cfg_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        await interaction.response.send_modal(ButtonModal())

    @discord.ui.button(label="📁 Canal", style=discord.ButtonStyle.primary, custom_id="cfg_channel")
    async def cfg_channel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        await interaction.response.send_modal(ChannelModal())

    @discord.ui.button(label="🚀 Publicar", style=discord.ButtonStyle.success, custom_id="cfg_publish")
    async def cfg_publish(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        await interaction.response.send_modal(PublishModal())


TICKET_CATEGORIES = {
    "suporte":  {"label": "🛠️ Suporte",  "desc": "Precisa de ajuda ou tem algum problema?"},
    "compras":  {"label": "🛒 Compras",   "desc": "Dúvidas ou pedidos relacionados a compras."},
    "parceria": {"label": "🤝 Parceria",  "desc": "Proposta de parceria com o servidor."},
}

async def create_ticket(interaction: discord.Interaction, tipo: str):
    guild  = interaction.guild
    member = interaction.user
    config = get_config(guild.id)
    category_id = config.get("category_id")
    category = guild.get_channel(int(category_id)) if category_id else None

    safe_name = f"{tipo}-{''.join(c for c in member.name.lower() if c.isalnum())}"
    existing = discord.utils.find(
        lambda ch: ch.name == safe_name and (category is None or ch.category_id == category.id),
        guild.text_channels
    )
    if existing:
        return await interaction.followup.send(f"❌ Você já tem um ticket de **{tipo}** aberto: {existing.mention}", ephemeral=True)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        member: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True),
    }
    for role in guild.roles:
        if role.permissions.administrator:
            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True)

    ticket_channel = await guild.create_text_channel(name=safe_name, category=category, overwrites=overwrites)
    save_ticket(ticket_channel.id, member.id, guild.id)

    info  = TICKET_CATEGORIES.get(tipo, {})
    cores = {"suporte": discord.Color.orange(), "compras": discord.Color.green(), "parceria": discord.Color.purple()}

    embed = discord.Embed(
        title=f"{info.get('label', '🎫 Ticket')} — Aberto",
        description=(
            f"Olá {member.mention}, seu ticket foi aberto com sucesso!\n\n"
            f"**Categoria:** {info.get('label', tipo)}\n"
            f"{info.get('desc', '')}\n\n"
            "Aguarde o atendimento de um administrador."
        ),
        color=cores.get(tipo, discord.Color.blurple()),
    )
    embed.set_footer(text=f"Ticket de {member}")

    await ticket_channel.send(content=member.mention, embed=embed, view=TicketAdminView())
    await interaction.followup.send(f"✅ Seu ticket foi criado: {ticket_channel.mention}", ephemeral=True)


class TicketDropdown(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Suporte",  value="suporte",  emoji="🛠️", description="Ajuda ou problemas gerais"),
            discord.SelectOption(label="Compras",  value="compras",  emoji="🛒", description="Dúvidas e pedidos de compra"),
            discord.SelectOption(label="Parceria", value="parceria", emoji="🤝", description="Proposta de parceria"),
        ]
        super().__init__(placeholder="📂 Selecione o tipo de ticket...", min_values=1, max_values=1, options=options, custom_id="ticket_dropdown")

    async def callback(self, interaction: discord.Interaction):
        tipo = self.values[0]

        # ✅ Sem restrição de horário — tickets podem ser abertos a qualquer hora
        await interaction.response.send_message(
            content="🔄 | Criando seu ticket...\n-# Em caso de demora, pode ser devido à alta demanda de tickets. Por favor, aguarde.",
            ephemeral=True
        )
        await asyncio.sleep(2)
        await create_ticket(interaction, tipo)


class OpenTicketView(discord.ui.View):
    def __init__(self, label=None, emoji=None):
        super().__init__(timeout=None)
        self.add_item(TicketDropdown())


class TicketAdminView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✋ Assumir", style=discord.ButtonStyle.success, custom_id="ticket_assume")
    async def assume(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Apenas administradores.", ephemeral=True)
        admin = interaction.user
        current_name = interaction.channel.name
        if "--" in current_name:
            current_name = current_name.split("--")[0]
        await interaction.channel.edit(name=f"{current_name}--{admin.name.lower().replace(' ', '')}")
        button.disabled = True
        button.label = f"✅ Assumido por {admin.display_name}"
        await interaction.message.edit(view=self)
        embed = discord.Embed(description=f"✋ **{admin.mention}** assumiu o atendimento deste ticket!", color=discord.Color.yellow())
        await interaction.response.send_message(embed=embed)

    @discord.ui.button(label="✏️ Renomear", style=discord.ButtonStyle.secondary, custom_id="ticket_rename")
    async def rename(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Apenas administradores.", ephemeral=True)
        await interaction.response.send_modal(RenameModal())

    @discord.ui.button(label="➕ Adicionar Membro", style=discord.ButtonStyle.primary, custom_id="ticket_add")
    async def add_member(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Apenas administradores.", ephemeral=True)
        await interaction.response.send_modal(AddMemberModal())

    @discord.ui.button(label="🔒 Finalizar", style=discord.ButtonStyle.danger, custom_id="ticket_close")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Apenas administradores.", ephemeral=True)
        await interaction.response.send_message("⚠️ Tem certeza que deseja **encerrar** este ticket? O canal será deletado.", view=ConfirmCloseView())


class ConfirmCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ Confirmar", style=discord.ButtonStyle.danger, custom_id="close_confirm")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message("❌ Apenas administradores.", ephemeral=True)
        delete_ticket(interaction.channel.id)
        await interaction.response.send_message("🔒 Encerrando o ticket em **5 segundos**...")
        await asyncio.sleep(5)
        await interaction.channel.delete()

    @discord.ui.button(label="❌ Cancelar", style=discord.ButtonStyle.secondary, custom_id="close_cancel")
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="✅ Encerramento cancelado.", view=None)


# ══════════════════════════════════════════════════════════
#   EVENTOS
# ══════════════════════════════════════════════════════════

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    update_last_message(message.channel.id)
    await bot.process_commands(message)


@bot.event
async def on_ready():
    global BOT_OWNER_ID
    app_info = await bot.application_info()
    BOT_OWNER_ID = app_info.owner.id
    print(f"👑 Dono do bot: {app_info.owner} ({BOT_OWNER_ID})")

    bot.add_view(SetupView())
    bot.add_view(TicketAdminView())
    bot.add_view(ConfirmCloseView())

    try:
        synced = await bot.tree.sync()
        print(f"✅ {len(synced)} comando(s) sincronizado(s)")
    except Exception as e:
        print(f"❌ Erro ao sincronizar: {e}")

    print(f"✅ Bot online como {bot.user} ({bot.user.id})")
    print("─" * 40)

    bot.loop.create_task(verificar_inatividade())


async def verificar_inatividade():
    await bot.wait_until_ready()
    INATIVIDADE_LIMITE = 10 * 60
    AVISO_EM = 8 * 60

    while not bot.is_closed():
        await asyncio.sleep(60)
        db = load_db()
        tickets = db.get("tickets", {})

        for channel_id, info in list(tickets.items()):
            try:
                channel = bot.get_channel(int(channel_id))
                if not channel:
                    continue

                last_msg = datetime.fromisoformat(info.get("last_message", datetime.now(timezone.utc).isoformat()))
                if last_msg.tzinfo is None:
                    last_msg = last_msg.replace(tzinfo=timezone.utc)

                inativo_ha = (datetime.now(timezone.utc) - last_msg).total_seconds()

                if inativo_ha >= AVISO_EM and not info.get("warned", False):
                    db["tickets"][channel_id]["warned"] = True
                    save_db(db)
                    await channel.send(
                        "⚠️ **Aviso de inatividade!**\n"
                        "Este ticket será fechado automaticamente em **2 minutos** por inatividade.\n"
                        "Envie uma mensagem para cancelar o encerramento automático."
                    )
                elif inativo_ha >= INATIVIDADE_LIMITE:
                    delete_ticket(channel_id)
                    try:
                        await channel.send("🔒 Ticket encerrado automaticamente por **10 minutos de inatividade**.")
                        await asyncio.sleep(5)
                        await channel.delete()
                    except Exception:
                        pass

            except Exception as e:
                print(f"Erro ao verificar ticket {channel_id}: {e}")


# ══════════════════════════════════════════════════════════
#   COMANDOS SLASH
# ══════════════════════════════════════════════════════════

@bot.tree.command(name="registrarservidor", description="🔐 Ativa o bot neste servidor com a senha")
async def registrarservidor(interaction: discord.Interaction):
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message("❌ Apenas o **dono** ou **administradores** podem registrar o servidor.", ephemeral=True)

    if guild_registrada(interaction.guild_id):
        return await interaction.response.send_message("✅ Este servidor já está **registrado e ativo**! Use `/setupticket` para configurar.", ephemeral=True)

    embed = discord.Embed(
        title="🔐 Ativação do Bot",
        description=(
            f"Para usar este bot, você precisa da **senha de ativação**.\n\n"
            f"📌 Acesse nosso servidor para obter a senha:\n**{SERVIDOR_OBRIG}**\n\n"
            f"Após obter a senha, clique no botão abaixo."
        ),
        color=discord.Color.orange(),
    )
    embed.set_footer(text="Ticket Bot • Registro")

    class AbrirModalView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=60)

        @discord.ui.button(label="🔑 Inserir Senha", style=discord.ButtonStyle.primary)
        async def abrir(self, inter: discord.Interaction, button: discord.ui.Button):
            await inter.response.send_modal(RegistroModal())

    await interaction.response.send_message(embed=embed, view=AbrirModalView(), ephemeral=True)


@bot.tree.command(name="verificarservers", description="👑 [DONO] Lista todos os servidores com o bot")
async def verificarservers(interaction: discord.Interaction):
    if interaction.user.id != BOT_OWNER_ID:
        return await interaction.response.send_message("❌ Apenas o **dono do bot** pode usar esse comando.", ephemeral=True)

    class SenhaOwnerModal(discord.ui.Modal, title="🔑 Verificação do Dono"):
        senha = discord.ui.TextInput(label="Senha", placeholder="Digite sua senha", required=True, style=discord.TextStyle.short)

        async def on_submit(self2, inter: discord.Interaction):
            if str(self2.senha).strip() != SENHA_OWNER:
                return await inter.response.send_message("❌ Senha incorreta.", ephemeral=True)

            guilds = bot.guilds
            db = load_db()
            registradas = db.get("guilds_registradas", {})

            desc = ""
            for g in guilds:
                status = "✅ Ativo" if registradas.get(str(g.id)) else "⏳ Pendente"
                desc += f"**{g.name}** `({g.id})`\n👥 {g.member_count} membros — {status}\n\n"

            embed = discord.Embed(
                title=f"🌐 Servidores com o Bot ({len(guilds)})",
                description=desc or "Nenhum servidor encontrado.",
                color=discord.Color.blurple(),
            )
            embed.set_footer(text=f"Total: {len(guilds)} servidor(es)")
            await inter.response.send_message(embed=embed, ephemeral=True)

    await interaction.response.send_modal(SenhaOwnerModal())


@bot.tree.command(name="setupticket", description="⚙️ Configura o sistema de tickets (apenas dono/admin)")
async def setupticket(interaction: discord.Interaction):
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message("❌ Apenas o **dono** ou **administradores** podem usar esse comando.", ephemeral=True)

    if not guild_registrada(interaction.guild_id):
        return await interaction.response.send_message("❌ **Servidor não registrado!**\n\nUse `/registrarservidor` para ativar o bot neste servidor.", ephemeral=True)

    embed = discord.Embed(
        title="⚙️ Painel de Configuração — Ticket Bot",
        description="Use os botões abaixo para configurar cada parte do sistema de tickets.",
        color=discord.Color.blurple(),
    )
    embed.add_field(name="1️⃣ Embed",    value="Título, descrição, cor e imagem", inline=True)
    embed.add_field(name="2️⃣ Botão",    value="Nome e emoji do botão",           inline=True)
    embed.add_field(name="3️⃣ Canal",    value="Categoria dos tickets",            inline=True)
    embed.add_field(name="4️⃣ Publicar", value="Envia o painel em um canal",       inline=True)
    embed.set_footer(text="Ticket Bot • Configuração")

    await interaction.response.send_message(embed=embed, view=SetupView(), ephemeral=True)


@bot.tree.command(name="desligarticket", description="🔴 [ADMIN] Fecha e deleta todos os tickets abertos no servidor")
async def desligarticket(interaction: discord.Interaction):
    # ── Verificação de permissão: dono do servidor OU administrador ──
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message(
            "❌ Apenas o **dono** ou **administradores** podem usar esse comando.",
            ephemeral=True
        )

    await interaction.response.defer(ephemeral=True)

    db = load_db()
    tickets = db.get("tickets", {})

    # Filtra apenas os tickets deste servidor
    tickets_do_servidor = {
        ch_id: info for ch_id, info in tickets.items()
        if info.get("guild_id") == str(interaction.guild_id)
    }

    if not tickets_do_servidor:
        return await interaction.followup.send("ℹ️ **Nenhum ticket aberto** encontrado neste servidor.", ephemeral=True)

    total   = len(tickets_do_servidor)
    fechados = 0
    erros    = 0

    for channel_id in list(tickets_do_servidor.keys()):
        try:
            channel = interaction.guild.get_channel(int(channel_id))
            delete_ticket(channel_id)
            if channel:
                try:
                    await channel.send("🔒 Este ticket foi **encerrado** por um administrador via `/desligarticket`.")
                    await asyncio.sleep(1)
                except Exception:
                    pass
                await channel.delete(reason=f"Encerramento em massa por {interaction.user}")
            fechados += 1
        except Exception as e:
            print(f"Erro ao deletar ticket {channel_id}: {e}")
            erros += 1

    embed = discord.Embed(
        title="🔴 Tickets Encerrados",
        description=(
            f"Todos os tickets foram encerrados com sucesso!\n\n"
            f"✅ **Fechados:** {fechados}\n"
            f"❌ **Erros:** {erros}\n"
            f"📋 **Total:** {total}"
        ),
        color=discord.Color.red(),
    )
    embed.set_footer(text=f"Executado por {interaction.user} • Ticket Bot")
    await interaction.followup.send(embed=embed, ephemeral=True)


# ══════════════════════════════════════════════════════════
#   INICIAR
# ══════════════════════════════════════════════════════════
bot.run(TOKEN)
