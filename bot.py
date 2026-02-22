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
#   🔐 SECURITY / SEGURANÇA
# ══════════════════════════════════════════════════════════
BOT_OWNER_ID   = 0
SENHA_REGISTRO = "registertevisbot"
SENHA_OWNER    = "tevis2010"
SERVIDOR_OBRIG = "https://discord.gg/virexstore"

DB_PATH = "ticket_config.json"

# ══════════════════════════════════════════════════════════
#   🌐 TRANSLATIONS
# ══════════════════════════════════════════════════════════
STRINGS = {
    "en": {
        # Dropdown
        "dropdown_placeholder": "📂 Select the ticket type...",
        "opt_support_label":    "Support",
        "opt_support_desc":     "Help or general issues",
        "opt_purchases_label":  "Purchases",
        "opt_purchases_desc":   "Purchase questions and orders",
        "opt_partner_label":    "Partnership",
        "opt_partner_desc":     "Partnership proposal",
        # Ticket categories
        "cat_support":     {"label": "🛠️ Support",    "desc": "Need help or having an issue?"},
        "cat_purchases":   {"label": "🛒 Purchases",   "desc": "Questions or requests related to purchases."},
        "cat_partnership": {"label": "🤝 Partnership", "desc": "Partnership proposal with the server."},
        # Ticket open embed
        "ticket_opened_title": "{label} — Opened",
        "ticket_opened_desc": (
            "Hello {mention}, your ticket has been successfully opened!\n\n"
            "**Category:** {label}\n{desc}\n\n"
            "Please wait for an administrator to assist you."
        ),
        "ticket_opened_footer": "Ticket by {user}",
        # Creating message
        "creating_ticket": "🔄 | Creating your ticket...\n-# If it takes a while, it may be due to high ticket demand. Please wait.",
        "ticket_created":  "✅ Your ticket has been created: {mention}",
        "ticket_exists":   "❌ You already have an open **{tipo}** ticket: {mention}",
        # Admin buttons
        "btn_claim":       "✋ Claim",
        "btn_rename":      "✏️ Rename",
        "btn_add":         "➕ Add Member",
        "btn_close":       "🔒 Close",
        "btn_confirm":     "✅ Confirm",
        "btn_cancel":      "❌ Cancel",
        "claimed_by":      "✋ **{mention}** has claimed this ticket!",
        "claimed_label":   "✅ Claimed by {name}",
        "close_confirm_msg": "⚠️ Are you sure you want to **close** this ticket? The channel will be deleted.",
        "closing_soon":    "🔒 Closing ticket in **5 seconds**...",
        "close_cancelled": "✅ Closure cancelled.",
        # Inactivity
        "inactivity_warning": (
            "⚠️ **Inactivity warning!**\n"
            "This ticket will be automatically closed in **2 minutes** due to inactivity.\n"
            "Send a message to cancel the automatic closure."
        ),
        "inactivity_closed": "🔒 Ticket automatically closed after **10 minutes of inactivity**.",
        # Mass close
        "mass_close_none":  "ℹ️ **No open tickets** found on this server.",
        "mass_close_msg":   "🔒 This ticket has been **closed** by an administrator via `/desligarticket`.",
        "mass_close_title": "🔴 Tickets Closed",
        "mass_close_desc":  "All tickets have been successfully closed!\n\n✅ **Closed:** {closed}\n❌ **Errors:** {errors}\n📋 **Total:** {total}",
        "mass_close_footer": "Executed by {user} • Ticket Bot",
        # Rename modal
        "rename_modal_title":   "Rename Ticket",
        "rename_label":         "New channel name",
        "rename_placeholder":   "e.g.: ticket-premium-sale",
        "rename_success":       "✅ Ticket renamed to **{name}**",
        # Add member modal
        "add_modal_title":      "Add Member to Ticket",
        "add_label":            "Member ID to add",
        "add_placeholder":      "e.g.: 123456789012345678",
        "add_not_found":        "❌ Member not found.",
        "add_success":          "✅ **{name}** has been added to the ticket!",
        # Setup panel
        "setup_title":  "⚙️ Configuration Panel — Ticket Bot",
        "setup_desc":   "Use the buttons below to configure each part of the ticket system.",
        "setup_f1n": "1️⃣ Embed",   "setup_f1v": "Title, description, color and image",
        "setup_f2n": "2️⃣ Button",  "setup_f2v": "Button name and emoji",
        "setup_f3n": "3️⃣ Channel", "setup_f3v": "Ticket category",
        "setup_f4n": "4️⃣ Publish", "setup_f4v": "Send the panel to a channel",
        "setup_footer": "Ticket Bot • Configuration",
        "btn_setup_embed":    "📋 Embed",
        "btn_setup_button":   "🔘 Button",
        "btn_setup_channel":  "📁 Channel",
        "btn_setup_publish":  "🚀 Publish",
        # Modals
        "embed_modal_title":   "Configure Ticket Embed",
        "embed_label_title":   "Embed Title",
        "embed_ph_title":      "e.g.: 🎫 Open a Ticket",
        "embed_label_desc":    "Description",
        "embed_ph_desc":       "e.g.: Click below to open your ticket.",
        "embed_label_color":   "Color (hex, e.g.: 5865F2)",
        "embed_label_image":   "Image URL (optional)",
        "embed_saved":         "✅ **Embed configured!** Click 🚀 Publish to send the panel.",
        "button_modal_title":  "Configure Ticket Button",
        "button_label_name":   "Button Name",
        "button_ph_name":      "e.g.: Open Ticket",
        "button_label_emoji":  "Button Emoji",
        "button_saved":        "✅ **Button configured!**",
        "channel_modal_title": "Configure Ticket Category",
        "channel_label":       "Category ID to open tickets in",
        "channel_ph":          "e.g.: 123456789012345678",
        "channel_not_found":   "❌ Category not found. Please check the ID.",
        "channel_saved":       "✅ **Category configured:** {name}",
        "publish_modal_title": "Publish Ticket Panel",
        "publish_label":       "Channel ID to send the panel to",
        "publish_ph":          "e.g.: 123456789012345678",
        "publish_not_found":   "❌ Channel not found.",
        "publish_success":     "✅ **Panel published in** {mention}!",
        "default_embed_title": "🎫 Support",
        "default_embed_desc":  "Click the button below to open a ticket.",
        # Registration
        "reg_modal_title":     "🔐 Register Server",
        "reg_label":           "Activation password",
        "reg_ph":              "Enter the password provided by the bot owner",
        "reg_no_perm":         "❌ No permission.",
        "reg_wrong_pass":      "❌ **Incorrect password!**\nPlease check the password and try again.",
        "reg_success_title":   "✅ Server Registered!",
        "reg_success_desc":    "**{name}** has been successfully activated!\n\nYou can now use `/setupticket` to configure the ticket system.",
        "reg_footer":          "Ticket Bot • Activated",
        "reg_embed_title":     "🔐 Bot Activation",
        "reg_embed_desc":      "To use this bot, you need the **activation password**.\n\n📌 Join our server to get the password:\n**{link}**\n\nAfter getting the password, click the button below.",
        "reg_embed_footer":    "Ticket Bot • Registration",
        "btn_enter_pass":      "🔑 Enter Password",
        "already_registered":  "✅ This server is already **registered and active**! Use `/setupticket` to configure.",
        "no_perm_register":    "❌ Only the **owner** or **administrators** can register the server.",
        "no_perm_setup":       "❌ Only the **owner** or **administrators** can use this command.",
        "not_registered":      "❌ **Server not registered!**\n\nUse `/registrarservidor` to activate the bot on this server.",
        "no_perm_admin":       "❌ Administrators only.",
        "no_perm_generic":     "❌ No permission.",
        # Owner verify
        "owner_modal_title":   "🔑 Owner Verification",
        "owner_pass_label":    "Password",
        "owner_pass_ph":       "Enter your password",
        "owner_wrong_pass":    "❌ Incorrect password.",
        "owner_servers_title": "🌐 Servers with the Bot ({count})",
        "owner_no_servers":    "No servers found.",
        "owner_footer":        "Total: {count} server(s)",
        "owner_active":        "✅ Active",
        "owner_pending":       "⏳ Pending",
        "owner_only":          "❌ Only the **bot owner** can use this command.",
        # Language
        "lang_set":            "✅ Language set to **English** 🇺🇸",
        "lang_no_perm":        "❌ Only the **owner** or **administrators** can change the language.",
    },
    "pt": {
        # Dropdown
        "dropdown_placeholder": "📂 Selecione o tipo de ticket...",
        "opt_support_label":    "Suporte",
        "opt_support_desc":     "Ajuda ou problemas gerais",
        "opt_purchases_label":  "Compras",
        "opt_purchases_desc":   "Dúvidas e pedidos de compra",
        "opt_partner_label":    "Parceria",
        "opt_partner_desc":     "Proposta de parceria",
        # Ticket categories
        "cat_support":     {"label": "🛠️ Suporte",  "desc": "Precisa de ajuda ou tem algum problema?"},
        "cat_purchases":   {"label": "🛒 Compras",   "desc": "Dúvidas ou pedidos relacionados a compras."},
        "cat_partnership": {"label": "🤝 Parceria",  "desc": "Proposta de parceria com o servidor."},
        # Ticket open embed
        "ticket_opened_title": "{label} — Aberto",
        "ticket_opened_desc": (
            "Olá {mention}, seu ticket foi aberto com sucesso!\n\n"
            "**Categoria:** {label}\n{desc}\n\n"
            "Aguarde o atendimento de um administrador."
        ),
        "ticket_opened_footer": "Ticket de {user}",
        # Creating message
        "creating_ticket": "🔄 | Criando seu ticket...\n-# Em caso de demora, pode ser devido à alta demanda de tickets. Por favor, aguarde.",
        "ticket_created":  "✅ Seu ticket foi criado: {mention}",
        "ticket_exists":   "❌ Você já tem um ticket de **{tipo}** aberto: {mention}",
        # Admin buttons
        "btn_claim":       "✋ Assumir",
        "btn_rename":      "✏️ Renomear",
        "btn_add":         "➕ Adicionar Membro",
        "btn_close":       "🔒 Finalizar",
        "btn_confirm":     "✅ Confirmar",
        "btn_cancel":      "❌ Cancelar",
        "claimed_by":      "✋ **{mention}** assumiu o atendimento deste ticket!",
        "claimed_label":   "✅ Assumido por {name}",
        "close_confirm_msg": "⚠️ Tem certeza que deseja **encerrar** este ticket? O canal será deletado.",
        "closing_soon":    "🔒 Encerrando o ticket em **5 segundos**...",
        "close_cancelled": "✅ Encerramento cancelado.",
        # Inactivity
        "inactivity_warning": (
            "⚠️ **Aviso de inatividade!**\n"
            "Este ticket será fechado automaticamente em **2 minutos** por inatividade.\n"
            "Envie uma mensagem para cancelar o encerramento automático."
        ),
        "inactivity_closed": "🔒 Ticket encerrado automaticamente por **10 minutos de inatividade**.",
        # Mass close
        "mass_close_none":  "ℹ️ **Nenhum ticket aberto** encontrado neste servidor.",
        "mass_close_msg":   "🔒 Este ticket foi **encerrado** por um administrador via `/desligarticket`.",
        "mass_close_title": "🔴 Tickets Encerrados",
        "mass_close_desc":  "Todos os tickets foram encerrados com sucesso!\n\n✅ **Fechados:** {closed}\n❌ **Erros:** {errors}\n📋 **Total:** {total}",
        "mass_close_footer": "Executado por {user} • Ticket Bot",
        # Rename modal
        "rename_modal_title":   "Renomear Ticket",
        "rename_label":         "Novo nome do canal",
        "rename_placeholder":   "ex: ticket-venda-premium",
        "rename_success":       "✅ Ticket renomeado para **{name}**",
        # Add member modal
        "add_modal_title":      "Adicionar Membro ao Ticket",
        "add_label":            "ID do membro a adicionar",
        "add_placeholder":      "ex: 123456789012345678",
        "add_not_found":        "❌ Membro não encontrado.",
        "add_success":          "✅ **{name}** foi adicionado ao ticket!",
        # Setup panel
        "setup_title":  "⚙️ Painel de Configuração — Ticket Bot",
        "setup_desc":   "Use os botões abaixo para configurar cada parte do sistema de tickets.",
        "setup_f1n": "1️⃣ Embed",   "setup_f1v": "Título, descrição, cor e imagem",
        "setup_f2n": "2️⃣ Botão",   "setup_f2v": "Nome e emoji do botão",
        "setup_f3n": "3️⃣ Canal",   "setup_f3v": "Categoria dos tickets",
        "setup_f4n": "4️⃣ Publicar","setup_f4v": "Envia o painel em um canal",
        "setup_footer": "Ticket Bot • Configuração",
        "btn_setup_embed":    "📋 Embed",
        "btn_setup_button":   "🔘 Botão",
        "btn_setup_channel":  "📁 Canal",
        "btn_setup_publish":  "🚀 Publicar",
        # Modals
        "embed_modal_title":   "Configurar Embed do Ticket",
        "embed_label_title":   "Título do Embed",
        "embed_ph_title":      "ex: 🎫 Abra um Ticket",
        "embed_label_desc":    "Descrição",
        "embed_ph_desc":       "ex: Clique abaixo para abrir seu ticket.",
        "embed_label_color":   "Cor (hex, ex: 5865F2)",
        "embed_label_image":   "URL da Imagem (opcional)",
        "embed_saved":         "✅ **Embed configurado!** Clique em 🚀 Publicar para enviar o painel.",
        "button_modal_title":  "Configurar Botão de Ticket",
        "button_label_name":   "Nome do Botão",
        "button_ph_name":      "ex: Abrir Ticket",
        "button_label_emoji":  "Emoji do Botão",
        "button_saved":        "✅ **Botão configurado!**",
        "channel_modal_title": "Configurar Categoria dos Tickets",
        "channel_label":       "ID da Categoria onde abrir tickets",
        "channel_ph":          "ex: 123456789012345678",
        "channel_not_found":   "❌ Categoria não encontrada. Verifique o ID.",
        "channel_saved":       "✅ **Categoria configurada:** {name}",
        "publish_modal_title": "Publicar Painel de Tickets",
        "publish_label":       "ID do Canal para enviar o painel",
        "publish_ph":          "ex: 123456789012345678",
        "publish_not_found":   "❌ Canal não encontrado.",
        "publish_success":     "✅ **Painel publicado em** {mention}!",
        "default_embed_title": "🎫 Suporte",
        "default_embed_desc":  "Clique no botão abaixo para abrir um ticket.",
        # Registration
        "reg_modal_title":     "🔐 Registrar Servidor",
        "reg_label":           "Senha de ativação",
        "reg_ph":              "Digite a senha fornecida pelo dono do bot",
        "reg_no_perm":         "❌ Sem permissão.",
        "reg_wrong_pass":      "❌ **Senha incorreta!**\nVerifique a senha e tente novamente.",
        "reg_success_title":   "✅ Servidor Registrado!",
        "reg_success_desc":    "**{name}** foi ativado com sucesso!\n\nAgora você pode usar `/setupticket` para configurar o sistema de tickets.",
        "reg_footer":          "Ticket Bot • Ativado",
        "reg_embed_title":     "🔐 Ativação do Bot",
        "reg_embed_desc":      "Para usar este bot, você precisa da **senha de ativação**.\n\n📌 Acesse nosso servidor para obter a senha:\n**{link}**\n\nApós obter a senha, clique no botão abaixo.",
        "reg_embed_footer":    "Ticket Bot • Registro",
        "btn_enter_pass":      "🔑 Inserir Senha",
        "already_registered":  "✅ Este servidor já está **registrado e ativo**! Use `/setupticket` para configurar.",
        "no_perm_register":    "❌ Apenas o **dono** ou **administradores** podem registrar o servidor.",
        "no_perm_setup":       "❌ Apenas o **dono** ou **administradores** podem usar esse comando.",
        "not_registered":      "❌ **Servidor não registrado!**\n\nUse `/registrarservidor` para ativar o bot neste servidor.",
        "no_perm_admin":       "❌ Apenas administradores.",
        "no_perm_generic":     "❌ Sem permissão.",
        # Owner verify
        "owner_modal_title":   "🔑 Verificação do Dono",
        "owner_pass_label":    "Senha",
        "owner_pass_ph":       "Digite sua senha",
        "owner_wrong_pass":    "❌ Senha incorreta.",
        "owner_servers_title": "🌐 Servidores com o Bot ({count})",
        "owner_no_servers":    "Nenhum servidor encontrado.",
        "owner_footer":        "Total: {count} servidor(es)",
        "owner_active":        "✅ Ativo",
        "owner_pending":       "⏳ Pendente",
        "owner_only":          "❌ Apenas o **dono do bot** pode usar esse comando.",
        # Language
        "lang_set":            "✅ Idioma definido para **Português** 🇧🇷",
        "lang_no_perm":        "❌ Apenas o **dono** ou **administradores** podem alterar o idioma.",
    },
}

def t(guild_id, key, **kwargs):
    """Get translated string for a guild."""
    lang = get_lang(guild_id)
    s = STRINGS.get(lang, STRINGS["en"])
    text = s.get(key, STRINGS["en"].get(key, key))
    if kwargs:
        text = text.format(**kwargs)
    return text

def tc(guild_id, cat_key):
    """Get translated ticket category dict."""
    lang = get_lang(guild_id)
    return STRINGS.get(lang, STRINGS["en"]).get(cat_key, STRINGS["en"].get(cat_key, {}))

# ══════════════════════════════════════════════════════════
#   🗄️ DATABASE
# ══════════════════════════════════════════════════════════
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

def get_lang(guild_id) -> str:
    db = load_db()
    return db.get(str(guild_id), {}).get("lang", "en")

def set_lang(guild_id, lang: str):
    set_config(guild_id, {"lang": lang})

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

# ══════════════════════════════════════════════════════════
#   🤖 BOT SETUP
# ══════════════════════════════════════════════════════════
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

def is_admin_or_owner(interaction: discord.Interaction) -> bool:
    return interaction.user.id == interaction.guild.owner_id or interaction.user.guild_permissions.administrator

# ══════════════════════════════════════════════════════════
#   📋 MODALS (dynamic, built per-guild language)
# ══════════════════════════════════════════════════════════

def make_embed_modal(guild_id):
    class EmbedModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "embed_modal_title"))
            self.gid = guild_id
            self.embed_title = discord.ui.TextInput(label=t(guild_id, "embed_label_title"), placeholder=t(guild_id, "embed_ph_title"), required=True)
            self.embed_desc  = discord.ui.TextInput(label=t(guild_id, "embed_label_desc"),  style=discord.TextStyle.paragraph, placeholder=t(guild_id, "embed_ph_desc"), required=True)
            self.embed_color = discord.ui.TextInput(label=t(guild_id, "embed_label_color"), placeholder="5865F2", required=False)
            self.embed_image = discord.ui.TextInput(label=t(guild_id, "embed_label_image"), required=False)
            self.add_item(self.embed_title)
            self.add_item(self.embed_desc)
            self.add_item(self.embed_color)
            self.add_item(self.embed_image)

        async def on_submit(self, interaction: discord.Interaction):
            set_config(self.gid, {
                "embed_title": str(self.embed_title),
                "embed_desc":  str(self.embed_desc),
                "embed_color": str(self.embed_color) or "5865F2",
                "embed_image": str(self.embed_image) or None,
            })
            await interaction.response.send_message(t(self.gid, "embed_saved"), ephemeral=True)
    return EmbedModal()


def make_button_modal(guild_id):
    class ButtonModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "button_modal_title"))
            self.gid = guild_id
            self.btn_label = discord.ui.TextInput(label=t(guild_id, "button_label_name"),  placeholder=t(guild_id, "button_ph_name"),  required=True)
            self.btn_emoji = discord.ui.TextInput(label=t(guild_id, "button_label_emoji"), placeholder="🎫", required=False)
            self.add_item(self.btn_label)
            self.add_item(self.btn_emoji)

        async def on_submit(self, interaction: discord.Interaction):
            set_config(self.gid, {
                "btn_label": str(self.btn_label),
                "btn_emoji": str(self.btn_emoji) or "🎫",
            })
            await interaction.response.send_message(t(self.gid, "button_saved"), ephemeral=True)
    return ButtonModal()


def make_channel_modal(guild_id):
    class ChannelModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "channel_modal_title"))
            self.gid = guild_id
            self.category_id = discord.ui.TextInput(label=t(guild_id, "channel_label"), placeholder=t(guild_id, "channel_ph"), required=True)
            self.add_item(self.category_id)

        async def on_submit(self, interaction: discord.Interaction):
            cat = interaction.guild.get_channel(int(str(self.category_id)))
            if not cat or not isinstance(cat, discord.CategoryChannel):
                return await interaction.response.send_message(t(self.gid, "channel_not_found"), ephemeral=True)
            set_config(self.gid, {"category_id": str(self.category_id)})
            await interaction.response.send_message(t(self.gid, "channel_saved", name=cat.name), ephemeral=True)
    return ChannelModal()


def make_publish_modal(guild_id):
    class PublishModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "publish_modal_title"))
            self.gid = guild_id
            self.publish_channel_id = discord.ui.TextInput(label=t(guild_id, "publish_label"), placeholder=t(guild_id, "publish_ph"), required=True)
            self.add_item(self.publish_channel_id)

        async def on_submit(self, interaction: discord.Interaction):
            channel = interaction.guild.get_channel(int(str(self.publish_channel_id)))
            if not channel:
                return await interaction.response.send_message(t(self.gid, "publish_not_found"), ephemeral=True)
            config = get_config(self.gid)
            try:
                color = discord.Color(int(config.get("embed_color", "5865F2").lstrip("#"), 16))
            except Exception:
                color = discord.Color.blurple()
            embed = discord.Embed(
                title=config.get("embed_title", t(self.gid, "default_embed_title")),
                description=config.get("embed_desc", t(self.gid, "default_embed_desc")),
                color=color,
            )
            if config.get("embed_image"):
                embed.set_image(url=config["embed_image"])
            await channel.send(embed=embed, view=OpenTicketView(self.gid))
            await interaction.response.send_message(t(self.gid, "publish_success", mention=channel.mention), ephemeral=True)
    return PublishModal()


def make_rename_modal(guild_id):
    class RenameModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "rename_modal_title"))
            self.gid = guild_id
            self.new_name = discord.ui.TextInput(label=t(guild_id, "rename_label"), placeholder=t(guild_id, "rename_placeholder"), required=True)
            self.add_item(self.new_name)

        async def on_submit(self, interaction: discord.Interaction):
            name = str(self.new_name).lower().replace(" ", "-")
            await interaction.channel.edit(name=name)
            await interaction.response.send_message(t(self.gid, "rename_success", name=name))
    return RenameModal()


def make_add_member_modal(guild_id):
    class AddMemberModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "add_modal_title"))
            self.gid = guild_id
            self.member_id = discord.ui.TextInput(label=t(guild_id, "add_label"), placeholder=t(guild_id, "add_placeholder"), required=True)
            self.add_item(self.member_id)

        async def on_submit(self, interaction: discord.Interaction):
            try:
                member = await interaction.guild.fetch_member(int(str(self.member_id)))
            except Exception:
                return await interaction.response.send_message(t(self.gid, "add_not_found"), ephemeral=True)
            await interaction.channel.set_permissions(member, view_channel=True, send_messages=True, read_message_history=True)
            await interaction.response.send_message(t(self.gid, "add_success", name=member.display_name))
    return AddMemberModal()


def make_registro_modal(guild_id):
    class RegistroModal(discord.ui.Modal):
        def __init__(self):
            super().__init__(title=t(guild_id, "reg_modal_title"))
            self.gid = guild_id
            self.senha_input = discord.ui.TextInput(label=t(guild_id, "reg_label"), placeholder=t(guild_id, "reg_ph"), required=True, style=discord.TextStyle.short)
            self.add_item(self.senha_input)

        async def on_submit(self, interaction: discord.Interaction):
            if not is_admin_or_owner(interaction):
                return await interaction.response.send_message(t(self.gid, "reg_no_perm"), ephemeral=True)
            if str(self.senha_input).strip() != SENHA_REGISTRO:
                return await interaction.response.send_message(t(self.gid, "reg_wrong_pass"), ephemeral=True)
            registrar_guild(interaction.guild_id)
            embed = discord.Embed(
                title=t(self.gid, "reg_success_title"),
                description=t(self.gid, "reg_success_desc", name=interaction.guild.name),
                color=discord.Color.green(),
            )
            embed.set_footer(text=t(self.gid, "reg_footer"))
            await interaction.response.send_message(embed=embed, ephemeral=True)
    return RegistroModal()


# ══════════════════════════════════════════════════════════
#   🖼️ VIEWS
# ══════════════════════════════════════════════════════════

class SetupView(discord.ui.View):
    """Persistent setup panel — uses custom_id so it survives restarts."""
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📋 Embed",    style=discord.ButtonStyle.primary,  custom_id="cfg_embed")
    async def cfg_embed(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction): return await interaction.response.send_message(t(interaction.guild_id, "no_perm_generic"), ephemeral=True)
        await interaction.response.send_modal(make_embed_modal(interaction.guild_id))

    @discord.ui.button(label="🔘 Button",   style=discord.ButtonStyle.primary,  custom_id="cfg_button")
    async def cfg_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction): return await interaction.response.send_message(t(interaction.guild_id, "no_perm_generic"), ephemeral=True)
        await interaction.response.send_modal(make_button_modal(interaction.guild_id))

    @discord.ui.button(label="📁 Channel",  style=discord.ButtonStyle.primary,  custom_id="cfg_channel")
    async def cfg_channel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction): return await interaction.response.send_message(t(interaction.guild_id, "no_perm_generic"), ephemeral=True)
        await interaction.response.send_modal(make_channel_modal(interaction.guild_id))

    @discord.ui.button(label="🚀 Publish",  style=discord.ButtonStyle.success,  custom_id="cfg_publish")
    async def cfg_publish(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction): return await interaction.response.send_message(t(interaction.guild_id, "no_perm_generic"), ephemeral=True)
        await interaction.response.send_modal(make_publish_modal(interaction.guild_id))


# ── Ticket categories map (key used in DB) ────────────────
CATEGORY_KEYS = {
    "en": {"support": "cat_support", "purchases": "cat_purchases", "partnership": "cat_partnership"},
    "pt": {"suporte": "cat_support", "compras":   "cat_purchases", "parceria":    "cat_partnership"},
}
CATEGORY_COLORS = {
    "cat_support":     discord.Color.orange(),
    "cat_purchases":   discord.Color.green(),
    "cat_partnership": discord.Color.purple(),
}


async def create_ticket(interaction: discord.Interaction, tipo: str, guild_id: int):
    guild  = interaction.guild
    member = interaction.user
    lang   = get_lang(guild_id)
    config = get_config(guild_id)

    category_id = config.get("category_id")
    category    = guild.get_channel(int(category_id)) if category_id else None

    safe_name = f"{tipo}-{''.join(c for c in member.name.lower() if c.isalnum())}"
    existing  = discord.utils.find(
        lambda ch: ch.name == safe_name and (category is None or ch.category_id == category.id),
        guild.text_channels
    )
    if existing:
        return await interaction.followup.send(t(guild_id, "ticket_exists", tipo=tipo, mention=existing.mention), ephemeral=True)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        member: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True),
    }
    for role in guild.roles:
        if role.permissions.administrator:
            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True)

    ticket_channel = await guild.create_text_channel(name=safe_name, category=category, overwrites=overwrites)
    save_ticket(ticket_channel.id, member.id, guild_id)

    cat_key  = CATEGORY_KEYS.get(lang, CATEGORY_KEYS["en"]).get(tipo, "cat_support")
    cat_info = tc(guild_id, cat_key)
    color    = CATEGORY_COLORS.get(cat_key, discord.Color.blurple())

    embed = discord.Embed(
        title=t(guild_id, "ticket_opened_title", label=cat_info.get("label", "🎫 Ticket")),
        description=t(guild_id, "ticket_opened_desc",
                      mention=member.mention,
                      label=cat_info.get("label", tipo),
                      desc=cat_info.get("desc", "")),
        color=color,
    )
    embed.set_footer(text=t(guild_id, "ticket_opened_footer", user=str(member)))

    await ticket_channel.send(content=member.mention, embed=embed, view=TicketAdminView(guild_id))
    await interaction.followup.send(t(guild_id, "ticket_created", mention=ticket_channel.mention), ephemeral=True)


class TicketDropdown(discord.ui.Select):
    def __init__(self, guild_id: int):
        self.gid = guild_id
        lang = get_lang(guild_id)
        s    = STRINGS.get(lang, STRINGS["en"])
        options = [
            discord.SelectOption(label=s["opt_support_label"],   value=s["opt_support_label"].lower(),   emoji="🛠️", description=s["opt_support_desc"]),
            discord.SelectOption(label=s["opt_purchases_label"],  value=s["opt_purchases_label"].lower(),  emoji="🛒", description=s["opt_purchases_desc"]),
            discord.SelectOption(label=s["opt_partner_label"],    value=s["opt_partner_label"].lower(),    emoji="🤝", description=s["opt_partner_desc"]),
        ]
        super().__init__(
            placeholder=s["dropdown_placeholder"],
            min_values=1, max_values=1,
            options=options,
            custom_id=f"ticket_dropdown_{guild_id}"
        )

    async def callback(self, interaction: discord.Interaction):
        tipo = self.values[0]
        await interaction.response.send_message(t(self.gid, "creating_ticket"), ephemeral=True)
        await asyncio.sleep(2)
        await create_ticket(interaction, tipo, self.gid)


class OpenTicketView(discord.ui.View):
    def __init__(self, guild_id: int):
        super().__init__(timeout=None)
        self.add_item(TicketDropdown(guild_id))


class TicketAdminView(discord.ui.View):
    def __init__(self, guild_id: int = 0):
        super().__init__(timeout=None)
        self.gid = guild_id

    @discord.ui.button(label="✋ Claim",        style=discord.ButtonStyle.success,   custom_id="ticket_assume")
    async def assume(self, interaction: discord.Interaction, button: discord.ui.Button):
        gid = interaction.guild_id
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(gid, "no_perm_admin"), ephemeral=True)
        admin = interaction.user
        current_name = interaction.channel.name
        if "--" in current_name:
            current_name = current_name.split("--")[0]
        await interaction.channel.edit(name=f"{current_name}--{admin.name.lower().replace(' ', '')}")
        button.disabled = True
        button.label = t(gid, "claimed_label", name=admin.display_name)
        await interaction.message.edit(view=self)
        embed = discord.Embed(description=t(gid, "claimed_by", mention=admin.mention), color=discord.Color.yellow())
        await interaction.response.send_message(embed=embed)

    @discord.ui.button(label="✏️ Rename",       style=discord.ButtonStyle.secondary, custom_id="ticket_rename")
    async def rename(self, interaction: discord.Interaction, button: discord.ui.Button):
        gid = interaction.guild_id
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(gid, "no_perm_admin"), ephemeral=True)
        await interaction.response.send_modal(make_rename_modal(gid))

    @discord.ui.button(label="➕ Add Member",   style=discord.ButtonStyle.primary,   custom_id="ticket_add")
    async def add_member(self, interaction: discord.Interaction, button: discord.ui.Button):
        gid = interaction.guild_id
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(gid, "no_perm_admin"), ephemeral=True)
        await interaction.response.send_modal(make_add_member_modal(gid))

    @discord.ui.button(label="🔒 Close",        style=discord.ButtonStyle.danger,    custom_id="ticket_close")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        gid = interaction.guild_id
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(gid, "no_perm_admin"), ephemeral=True)
        await interaction.response.send_message(t(gid, "close_confirm_msg"), view=ConfirmCloseView())


class ConfirmCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ Confirm", style=discord.ButtonStyle.danger,     custom_id="close_confirm")
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        gid = interaction.guild_id
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(gid, "no_perm_admin"), ephemeral=True)
        delete_ticket(interaction.channel.id)
        await interaction.response.send_message(t(gid, "closing_soon"))
        await asyncio.sleep(5)
        await interaction.channel.delete()

    @discord.ui.button(label="❌ Cancel", style=discord.ButtonStyle.secondary,   custom_id="close_cancel")
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content=t(interaction.guild_id, "close_cancelled"), view=None)


# ══════════════════════════════════════════════════════════
#   📡 EVENTS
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
    print(f"👑 Bot owner: {app_info.owner} ({BOT_OWNER_ID})")

    bot.add_view(SetupView())
    bot.add_view(TicketAdminView())
    bot.add_view(ConfirmCloseView())

    try:
        synced = await bot.tree.sync()
        print(f"✅ {len(synced)} command(s) synced")
    except Exception as e:
        print(f"❌ Sync error: {e}")

    print(f"✅ Bot online as {bot.user} ({bot.user.id})")
    print("─" * 40)
    bot.loop.create_task(verificar_inatividade())


async def verificar_inatividade():
    await bot.wait_until_ready()
    INATIVIDADE_LIMITE = 10 * 60
    AVISO_EM           = 8  * 60

    while not bot.is_closed():
        await asyncio.sleep(60)
        db      = load_db()
        tickets = db.get("tickets", {})

        for channel_id, info in list(tickets.items()):
            try:
                channel = bot.get_channel(int(channel_id))
                if not channel:
                    continue
                gid      = int(info.get("guild_id", 0))
                last_msg = datetime.fromisoformat(info.get("last_message", datetime.now(timezone.utc).isoformat()))
                if last_msg.tzinfo is None:
                    last_msg = last_msg.replace(tzinfo=timezone.utc)
                inativo_ha = (datetime.now(timezone.utc) - last_msg).total_seconds()

                if inativo_ha >= AVISO_EM and not info.get("warned", False):
                    db["tickets"][channel_id]["warned"] = True
                    save_db(db)
                    await channel.send(t(gid, "inactivity_warning"))
                elif inativo_ha >= INATIVIDADE_LIMITE:
                    delete_ticket(channel_id)
                    try:
                        await channel.send(t(gid, "inactivity_closed"))
                        await asyncio.sleep(5)
                        await channel.delete()
                    except Exception:
                        pass
            except Exception as e:
                print(f"Error checking ticket {channel_id}: {e}")


# ══════════════════════════════════════════════════════════
#   🌐 /ticketidioma — Language selector
# ══════════════════════════════════════════════════════════

class LangView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    @discord.ui.button(label="🇺🇸 English", style=discord.ButtonStyle.primary,  custom_id="lang_en")
    async def lang_en(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(interaction.guild_id, "lang_no_perm"), ephemeral=True)
        set_lang(interaction.guild_id, "en")
        await interaction.response.edit_message(
            content=t(interaction.guild_id, "lang_set"),
            view=None
        )

    @discord.ui.button(label="🇧🇷 Português", style=discord.ButtonStyle.success, custom_id="lang_pt")
    async def lang_pt(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not is_admin_or_owner(interaction):
            return await interaction.response.send_message(t(interaction.guild_id, "lang_no_perm"), ephemeral=True)
        set_lang(interaction.guild_id, "pt")
        await interaction.response.edit_message(
            content=t(interaction.guild_id, "lang_set"),
            view=None
        )


@bot.tree.command(name="ticketidioma", description="🌐 Choose the bot language / Escolha o idioma do bot")
async def ticketidioma(interaction: discord.Interaction):
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message(t(interaction.guild_id, "lang_no_perm"), ephemeral=True)

    await interaction.response.send_message(
        "🌐 **Choose the language / Escolha o idioma:**",
        view=LangView(),
        ephemeral=True
    )


# ══════════════════════════════════════════════════════════
#   📌 SLASH COMMANDS
# ══════════════════════════════════════════════════════════

@bot.tree.command(name="registrarservidor", description="🔐 Activate the bot on this server / Ativar o bot neste servidor")
async def registrarservidor(interaction: discord.Interaction):
    gid = interaction.guild_id
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message(t(gid, "no_perm_register"), ephemeral=True)
    if guild_registrada(gid):
        return await interaction.response.send_message(t(gid, "already_registered"), ephemeral=True)

    embed = discord.Embed(
        title=t(gid, "reg_embed_title"),
        description=t(gid, "reg_embed_desc", link=SERVIDOR_OBRIG),
        color=discord.Color.orange(),
    )
    embed.set_footer(text=t(gid, "reg_embed_footer"))

    class AbrirModalView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=60)

        @discord.ui.button(label="🔑 Enter Password / Inserir Senha", style=discord.ButtonStyle.primary)
        async def abrir(self, inter: discord.Interaction, button: discord.ui.Button):
            await inter.response.send_modal(make_registro_modal(inter.guild_id))

    await interaction.response.send_message(embed=embed, view=AbrirModalView(), ephemeral=True)


@bot.tree.command(name="verificarservers", description="👑 [OWNER] List all servers with the bot")
async def verificarservers(interaction: discord.Interaction):
    if interaction.user.id != BOT_OWNER_ID:
        return await interaction.response.send_message(t(interaction.guild_id, "owner_only"), ephemeral=True)

    class SenhaOwnerModal(discord.ui.Modal, title="🔑 Owner Verification"):
        senha = discord.ui.TextInput(label="Password", placeholder="Enter your password", required=True, style=discord.TextStyle.short)

        async def on_submit(self2, inter: discord.Interaction):
            if str(self2.senha).strip() != SENHA_OWNER:
                return await inter.response.send_message(t(inter.guild_id, "owner_wrong_pass"), ephemeral=True)

            guilds    = bot.guilds
            db        = load_db()
            registradas = db.get("guilds_registradas", {})
            desc = ""
            for g in guilds:
                status = t(inter.guild_id, "owner_active") if registradas.get(str(g.id)) else t(inter.guild_id, "owner_pending")
                desc += f"**{g.name}** `({g.id})`\n👥 {g.member_count} members — {status}\n\n"

            embed = discord.Embed(
                title=t(inter.guild_id, "owner_servers_title", count=len(guilds)),
                description=desc or t(inter.guild_id, "owner_no_servers"),
                color=discord.Color.blurple(),
            )
            embed.set_footer(text=t(inter.guild_id, "owner_footer", count=len(guilds)))
            await inter.response.send_message(embed=embed, ephemeral=True)

    await interaction.response.send_modal(SenhaOwnerModal())


@bot.tree.command(name="setupticket", description="⚙️ Configure the ticket system / Configurar o sistema de tickets")
async def setupticket(interaction: discord.Interaction):
    gid = interaction.guild_id
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message(t(gid, "no_perm_setup"), ephemeral=True)
    if not guild_registrada(gid):
        return await interaction.response.send_message(t(gid, "not_registered"), ephemeral=True)

    embed = discord.Embed(
        title=t(gid, "setup_title"),
        description=t(gid, "setup_desc"),
        color=discord.Color.blurple(),
    )
    embed.add_field(name=t(gid, "setup_f1n"), value=t(gid, "setup_f1v"), inline=True)
    embed.add_field(name=t(gid, "setup_f2n"), value=t(gid, "setup_f2v"), inline=True)
    embed.add_field(name=t(gid, "setup_f3n"), value=t(gid, "setup_f3v"), inline=True)
    embed.add_field(name=t(gid, "setup_f4n"), value=t(gid, "setup_f4v"), inline=True)
    embed.set_footer(text=t(gid, "setup_footer"))

    await interaction.response.send_message(embed=embed, view=SetupView(), ephemeral=True)


@bot.tree.command(name="desligarticket", description="🔴 [ADMIN] Close all open tickets / Fechar todos os tickets abertos")
async def desligarticket(interaction: discord.Interaction):
    gid = interaction.guild_id
    if not is_admin_or_owner(interaction):
        return await interaction.response.send_message(t(gid, "no_perm_setup"), ephemeral=True)

    await interaction.response.defer(ephemeral=True)

    db      = load_db()
    tickets = db.get("tickets", {})
    tickets_do_servidor = {
        ch_id: info for ch_id, info in tickets.items()
        if info.get("guild_id") == str(gid)
    }

    if not tickets_do_servidor:
        return await interaction.followup.send(t(gid, "mass_close_none"), ephemeral=True)

    total    = len(tickets_do_servidor)
    fechados = 0
    erros    = 0

    for channel_id in list(tickets_do_servidor.keys()):
        try:
            channel = interaction.guild.get_channel(int(channel_id))
            delete_ticket(channel_id)
            if channel:
                try:
                    await channel.send(t(gid, "mass_close_msg"))
                    await asyncio.sleep(1)
                except Exception:
                    pass
                await channel.delete(reason=f"Mass closure by {interaction.user}")
            fechados += 1
        except Exception as e:
            print(f"Error deleting ticket {channel_id}: {e}")
            erros += 1

    embed = discord.Embed(
        title=t(gid, "mass_close_title"),
        description=t(gid, "mass_close_desc", closed=fechados, errors=erros, total=total),
        color=discord.Color.red(),
    )
    embed.set_footer(text=t(gid, "mass_close_footer", user=str(interaction.user)))
    await interaction.followup.send(embed=embed, ephemeral=True)


# ══════════════════════════════════════════════════════════
#   🚀 START
# ══════════════════════════════════════════════════════════
bot.run(TOKEN)
