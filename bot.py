import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")

HELP_COMMANDS = {
    "moedas": (
        "🪙 /moedas [link]\n\n"
        "Gera um link do produto com o maior desconto disponível em Moedas do AliExpress.\n\n"
        "As Moedas são acumuladas diariamente e podem dar até 24% de desconto no produto.\n\n"
        "Exemplo:\n/moedas https://pt.aliexpress.com/item/..."
    ),
    "super": (
        "⭐️ /super [link]\n\n"
        "Gera um link de Super Oferta do produto no AliExpress.\n\n"
        "Exemplo:\n/super https://pt.aliexpress.com/item/..."
    ),
    "relampago": (
        "⚡️ /relampago [link]\n\n"
        "Gera um link de Oferta Relâmpago do produto no AliExpress.\n\n"
        "Exemplo:\n/relampago https://pt.aliexpress.com/item/..."
    ),
    "carrinho": (
        "🔗 /carrinho [link]\n\n"
        "Gera 3 links do seu carrinho com diferentes descontos de Moedas disponíveis.\n\n"
        "Verifique qual dos 3 links ficou mais barato antes de finalizar a compra.\n\n"
        "Exemplo:\n/carrinho https://www.aliexpress.com/p/trade/confirm.html?..."
    ),
    "promo": (
        "🎁 /promo [link]\n\n"
        "Gera todos os links de desconto do produto de uma vez só: Moedas, Super Oferta e Oferta Relâmpago.\n\n"
        "Exemplo:\n/promo https://pt.aliexpress.com/item/..."
    ),
}

HELP_TEXT = (
    "📋 Comandos disponíveis:\n\n"
    "Exemplo de uso: /moedas https://pt.aliexpress.com/item/...\n\n"
    "/carrinho [link] — Gera link com maior desconto de Moedas em todos os itens do carrinho\n"
    "/moedas [link] — Gera link com o maior desconto disponível em Moedas do AliExpress\n"
    "/promo [link] — Gera TODOS os links de desconto de uma vez só\n"
    "/relampago [link] — Gera link de Oferta Relâmpago do AliExpress\n"
    "/super [link] — Gera link de Super Ofertas do AliExpress\n\n"
    "───────────────────────\n"
    "💡 Para detalhes de um comando: /help [comando]\n"
    "Exemplo: /help moedas"
)


def _username(update: Update) -> str:
    user = update.effective_user
    return f"@{user.username}" if user.username else user.first_name


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    name = _username(update)
    await update.message.reply_text(
        f"Olá, {name} 👊🏻\n\n"
        "Bem-vindo ao @DescontosdoRyu_bot!\n\n"
        "Aqui você transforma qualquer link do AliExpress no maior desconto disponível "
        "— via Moedas, Cupons e Ofertas Especiais.\n\n"
        "Digite /help para ver todos os comandos."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if context.args:
        cmd = context.args[0].lower()
        text = HELP_COMMANDS.get(cmd, f"Comando /{cmd} não encontrado. Use /help para ver a lista.")
    else:
        text = HELP_TEXT
    await update.message.reply_text(text)
