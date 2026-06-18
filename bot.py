import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv
from aliexpress import (
    extract_product_id,
    build_product_url,
    build_cart_url,
    generate_affiliate_link,
    SOURCE_MOEDAS,
    SOURCE_SUPER,
    SOURCE_RELAMPAGO,
)
from discord_log import log_link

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


def _get_link_arg(context) -> str | None:
    return context.args[0] if context.args else None


async def _delete_user_message(update: Update) -> None:
    try:
        await update.message.delete()
    except Exception:
        pass


async def moedas(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _delete_user_message(update)
    name = _username(update)
    url = _get_link_arg(context)
    if not url:
        await update.message.reply_text(
            f"Opa, {name}! 😅 Você esqueceu de enviar o link.\n\n"
            "Tenta assim:\n/moedas https://pt.aliexpress.com/item/..."
        )
        return

    product_id = extract_product_id(url)
    if not product_id:
        await update.message.reply_text(
            "Hmm, não consegui reconhecer esse link. 🤔\n\n"
            "Certifique-se de enviar um link válido do AliExpress e tente novamente!"
        )
        return

    try:
        link = generate_affiliate_link(build_product_url(product_id, SOURCE_MOEDAS))
        log_link("moedas", name, url, [link])
        await update.message.reply_text(
            f"🪙 Olá, {name}!\n\n"
            f"Seu link com desconto máximo em Moedas foi gerado:\n"
            f"👉 {link}\n\n"
            "💡 As Moedas podem dar até 24% de desconto no produto!"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )


async def super_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _delete_user_message(update)
    name = _username(update)
    url = _get_link_arg(context)
    if not url:
        await update.message.reply_text(
            f"Opa, {name}! 😅 Você esqueceu de enviar o link.\n\n"
            "Tenta assim:\n/super https://pt.aliexpress.com/item/..."
        )
        return

    product_id = extract_product_id(url)
    if not product_id:
        await update.message.reply_text(
            "Hmm, não consegui reconhecer esse link. 🤔\n\n"
            "Certifique-se de enviar um link válido do AliExpress e tente novamente!"
        )
        return

    try:
        link = generate_affiliate_link(build_product_url(product_id, SOURCE_SUPER))
        log_link("super", name, url, [link])
        await update.message.reply_text(
            f"⭐️ Olá, {name}!\n\n"
            f"Seu link de Super Oferta foi gerado:\n"
            f"👉 {link}"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )


async def relampago(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _delete_user_message(update)
    name = _username(update)
    url = _get_link_arg(context)
    if not url:
        await update.message.reply_text(
            f"Opa, {name}! 😅 Você esqueceu de enviar o link.\n\n"
            "Tenta assim:\n/relampago https://pt.aliexpress.com/item/..."
        )
        return

    product_id = extract_product_id(url)
    if not product_id:
        await update.message.reply_text(
            "Hmm, não consegui reconhecer esse link. 🤔\n\n"
            "Certifique-se de enviar um link válido do AliExpress e tente novamente!"
        )
        return

    try:
        link = generate_affiliate_link(
            build_product_url(product_id, SOURCE_RELAMPAGO),
            promotion_link_type=2,
        )
        log_link("relampago", name, url, [link])
        await update.message.reply_text(
            f"⚡️⚡️ Olá, {name}!\n\n"
            f"Seu link de Oferta Relâmpago foi gerado:\n"
            f"👉 {link}"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )


async def carrinho(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _delete_user_message(update)
    name = _username(update)
    url = _get_link_arg(context)
    if not url:
        await update.message.reply_text(
            f"Opa, {name}! 😅 Você esqueceu de enviar o link.\n\n"
            "Tenta assim:\n/carrinho https://www.aliexpress.com/p/trade/confirm.html?..."
        )
        return

    try:
        link1 = generate_affiliate_link(build_cart_url(url, SOURCE_MOEDAS), promotion_link_type=2)
        link2 = generate_affiliate_link(build_cart_url(url, SOURCE_SUPER), promotion_link_type=2)
        link3 = generate_affiliate_link(build_cart_url(url, SOURCE_RELAMPAGO), promotion_link_type=2)
        log_link("carrinho", name, url, [link1, link2, link3])
        await update.message.reply_text(
            f"🔗💰 Olá, {name}!\n\n"
            "Links com desconto de Moedas no carrinho gerados:\n\n"
            f"Link 1 - {link1}\n"
            f"Link 2 - {link2}\n"
            f"Link 3 - {link3}\n\n"
            "💡 Verifique qual link ficou mais barato antes de finalizar a compra!"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )


async def promo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _delete_user_message(update)
    name = _username(update)
    url = _get_link_arg(context)
    if not url:
        await update.message.reply_text(
            f"Opa, {name}! 😅 Você esqueceu de enviar o link.\n\n"
            "Tenta assim:\n/promo https://pt.aliexpress.com/item/..."
        )
        return

    product_id = extract_product_id(url)
    if not product_id:
        await update.message.reply_text(
            "Hmm, não consegui reconhecer esse link. 🤔\n\n"
            "Certifique-se de enviar um link válido do AliExpress e tente novamente!"
        )
        return

    try:
        link_moedas = generate_affiliate_link(build_product_url(product_id, SOURCE_MOEDAS))
        link_super = generate_affiliate_link(build_product_url(product_id, SOURCE_SUPER))
        link_relampago = generate_affiliate_link(
            build_product_url(product_id, SOURCE_RELAMPAGO),
            promotion_link_type=2,
        )
        log_link("promo", name, url, [link_moedas, link_super, link_relampago])
        await update.message.reply_text(
            f"🎁 Olá, {name}!\n\n"
            "Todos os seus links de desconto foram gerados:\n\n"
            f"🪙 Moedas: {link_moedas}\n"
            f"⭐️ Super: {link_super}\n"
            f"⚡️ Relâmpago: {link_relampago}"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )


def main() -> None:
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("moedas", moedas))
    app.add_handler(CommandHandler("super", super_command))
    app.add_handler(CommandHandler("relampago", relampago))
    app.add_handler(CommandHandler("carrinho", carrinho))
    app.add_handler(CommandHandler("promo", promo))
    app.run_polling()


if __name__ == "__main__":
    main()
