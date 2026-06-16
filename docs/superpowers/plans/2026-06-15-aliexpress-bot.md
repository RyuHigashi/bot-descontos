# Bot de Descontos AliExpress — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar um bot Telegram (@DescontosdoRyu_bot) que gera links de afiliado do AliExpress com desconto via Moedas, Super Ofertas e Ofertas Relâmpago.

**Architecture:** Dois arquivos: `aliexpress.py` isola toda a lógica da API do AliExpress (extração de ID, construção de URL, assinatura SHA256, chamada HTTP); `bot.py` contém apenas os handlers assíncronos do Telegram. Cada comando extrai o link enviado pelo usuário, chama funções de `aliexpress.py` e formata a resposta.

**Tech Stack:** Python 3, python-telegram-bot 22.8 (async), requests, python-dotenv, pytest, hashlib (stdlib), urllib.parse (stdlib).

---

## Estrutura de Arquivos

| Arquivo | Responsabilidade |
|---|---|
| `aliexpress.py` | Extração de productId, construção de URLs, assinatura SHA256, chamada à API |
| `bot.py` | Handlers assíncronos do Telegram, formatação de mensagens, entry point |
| `tests/__init__.py` | Torna `tests/` um pacote Python |
| `tests/test_aliexpress.py` | Testes unitários de `aliexpress.py` |
| `.env` | Credenciais (já existe) |

---

## Task 1: Setup do ambiente de testes

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/test_aliexpress.py` (esqueleto vazio)

- [ ] **Step 1: Instalar pytest no venv**

```bash
source venv/bin/activate
pip install pytest
```

Esperado: `Successfully installed pytest-...`

- [ ] **Step 2: Criar diretório de testes**

```bash
mkdir -p tests
touch tests/__init__.py
```

- [ ] **Step 3: Criar esqueleto de test_aliexpress.py**

Criar `tests/test_aliexpress.py`:

```python
import pytest
from unittest.mock import patch, MagicMock
```

- [ ] **Step 4: Verificar que pytest roda**

```bash
pytest tests/ -v
```

Esperado: `no tests ran` (sem erros de importação)

- [ ] **Step 5: Commit**

```bash
git init
git add tests/
git commit -m "chore: setup pytest"
```

---

## Task 2: Implementar `extract_product_id`

**Files:**
- Create: `aliexpress.py` (início)
- Modify: `tests/test_aliexpress.py`

- [ ] **Step 1: Escrever os testes**

Adicionar em `tests/test_aliexpress.py`:

```python
from aliexpress import extract_product_id

def test_extrai_id_de_url_item():
    url = "https://pt.aliexpress.com/item/1005007058480412.html"
    assert extract_product_id(url) == "1005007058480412"

def test_extrai_id_de_url_i():
    url = "https://pt.aliexpress.com/i/1005007058480412.html"
    assert extract_product_id(url) == "1005007058480412"

def test_extrai_id_com_parametros():
    url = "https://pt.aliexpress.com/item/1005007058480412.html?spm=a2g0o.tm1000063464.d0.d0"
    assert extract_product_id(url) == "1005007058480412"

def test_retorna_none_para_link_invalido():
    assert extract_product_id("https://google.com") is None

def test_retorna_none_para_string_vazia():
    assert extract_product_id("") is None
```

- [ ] **Step 2: Rodar testes para confirmar falha**

```bash
pytest tests/test_aliexpress.py -v
```

Esperado: `ImportError: cannot import name 'extract_product_id' from 'aliexpress'`

- [ ] **Step 3: Criar `aliexpress.py` com a função**

```python
import re
import hashlib
import time
import json
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import requests
from dotenv import load_dotenv
import os

load_dotenv()

APP_KEY = os.getenv("ALI_APP_KEY")
APP_SECRET = os.getenv("ALI_APP_SECRET")
TRACKING_ID = os.getenv("ALI_TRACKING_ID")
API_ENDPOINT = "https://api-sg.aliexpress.com/sync"

SOURCE_MOEDAS = 620
SOURCE_SUPER = 562
SOURCE_RELAMPAGO = 561


def extract_product_id(url: str) -> str | None:
    match = re.search(r"/(?:item|i)/(\d+)\.html", url)
    return match.group(1) if match else None
```

- [ ] **Step 4: Rodar testes para confirmar aprovação**

```bash
pytest tests/test_aliexpress.py::test_extrai_id_de_url_item tests/test_aliexpress.py::test_extrai_id_de_url_i tests/test_aliexpress.py::test_extrai_id_com_parametros tests/test_aliexpress.py::test_retorna_none_para_link_invalido tests/test_aliexpress.py::test_retorna_none_para_string_vazia -v
```

Esperado: `5 passed`

- [ ] **Step 5: Commit**

```bash
git add aliexpress.py tests/test_aliexpress.py
git commit -m "feat: implement extract_product_id"
```

---

## Task 3: Implementar `build_product_url` e `build_cart_url`

**Files:**
- Modify: `aliexpress.py`
- Modify: `tests/test_aliexpress.py`

- [ ] **Step 1: Escrever os testes**

Adicionar em `tests/test_aliexpress.py`:

```python
from aliexpress import extract_product_id, build_product_url, build_cart_url, SOURCE_MOEDAS, SOURCE_SUPER, SOURCE_RELAMPAGO

def test_build_product_url_moedas():
    url = build_product_url("1005007058480412", SOURCE_MOEDAS)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=620"

def test_build_product_url_super():
    url = build_product_url("1005007058480412", SOURCE_SUPER)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=562"

def test_build_product_url_relampago():
    url = build_product_url("1005007058480412", SOURCE_RELAMPAGO)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=561"

def test_build_cart_url_adiciona_extra_params():
    cart_url = "https://www.aliexpress.com/p/trade/confirm.html?availableProductShopcartIds=81025630780072"
    result = build_cart_url(cart_url, SOURCE_MOEDAS)
    assert "extraParams" in result
    assert "620" in result

def test_build_cart_url_preserva_params_originais():
    cart_url = "https://www.aliexpress.com/p/trade/confirm.html?availableProductShopcartIds=81025630780072"
    result = build_cart_url(cart_url, SOURCE_MOEDAS)
    assert "availableProductShopcartIds=81025630780072" in result
```

- [ ] **Step 2: Rodar testes para confirmar falha**

```bash
pytest tests/test_aliexpress.py -k "build" -v
```

Esperado: `ImportError` ou `FAILED`

- [ ] **Step 3: Implementar as funções em `aliexpress.py`**

Adicionar após `extract_product_id`:

```python
def build_product_url(product_id: str, source_type: int) -> str:
    return f"https://pt.aliexpress.com/i/{product_id}.html?sourceType={source_type}"


def build_cart_url(cart_url: str, source_type: int) -> str:
    parsed = urlparse(cart_url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    extra = json.dumps({"channelInfo": {"sourceType": str(source_type)}})
    params["extraParams"] = [extra]
    new_query = urlencode(params, doseq=True)
    return urlunparse(parsed._replace(query=new_query))
```

- [ ] **Step 4: Rodar testes para confirmar aprovação**

```bash
pytest tests/test_aliexpress.py -v
```

Esperado: todos os testes `passed`

- [ ] **Step 5: Commit**

```bash
git add aliexpress.py tests/test_aliexpress.py
git commit -m "feat: implement build_product_url and build_cart_url"
```

---

## Task 4: Implementar `generate_affiliate_link` com assinatura SHA256

**Files:**
- Modify: `aliexpress.py`
- Modify: `tests/test_aliexpress.py`

- [ ] **Step 1: Escrever os testes**

Adicionar em `tests/test_aliexpress.py`:

```python
from aliexpress import extract_product_id, build_product_url, build_cart_url, generate_affiliate_link, SOURCE_MOEDAS, SOURCE_SUPER, SOURCE_RELAMPAGO

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_retorna_link(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 200,
                "resp_msg": "succeed",
                "result": {
                    "promotion_links": {
                        "promotion_link": [
                            {"promotion_link": "https://s.click.aliexpress.com/e/_test123"}
                        ]
                    }
                }
            }
        }
    }
    mock_post.return_value = mock_response

    result = generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=620")
    assert result == "https://s.click.aliexpress.com/e/_test123"

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_lanca_excecao_em_erro(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 500,
                "resp_msg": "internal error"
            }
        }
    }
    mock_post.return_value = mock_response

    with pytest.raises(Exception):
        generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=620")

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_usa_promotion_link_type(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 200,
                "resp_msg": "succeed",
                "result": {
                    "promotion_links": {
                        "promotion_link": [
                            {"promotion_link": "https://s.click.aliexpress.com/e/_short"}
                        ]
                    }
                }
            }
        }
    }
    mock_post.return_value = mock_response

    result = generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=561", promotion_link_type=2)
    assert result == "https://s.click.aliexpress.com/e/_short"
    call_data = mock_post.call_args
    assert call_data.kwargs["params"]["promotion_link_type"] == "2"
```

- [ ] **Step 2: Rodar testes para confirmar falha**

```bash
pytest tests/test_aliexpress.py -k "generate" -v
```

Esperado: `ImportError` ou `FAILED`

- [ ] **Step 3: Implementar `_sign` e `generate_affiliate_link` em `aliexpress.py`**

Adicionar após `build_cart_url`:

```python
def _sign(params: dict, secret: str) -> str:
    sorted_params = sorted(params.items())
    sign_str = secret + "".join(f"{k}{v}" for k, v in sorted_params) + secret
    return hashlib.sha256(sign_str.encode("utf-8")).hexdigest().upper()


def generate_affiliate_link(url: str, promotion_link_type: int = 0) -> str:
    params = {
        "app_key": APP_KEY,
        "method": "aliexpress.affiliate.link.generate",
        "sign_method": "sha256",
        "timestamp": str(int(time.time() * 1000)),
        "source_values": url,
        "promotion_link_type": str(promotion_link_type),
        "tracking_id": TRACKING_ID,
    }
    params["sign"] = _sign(params, APP_SECRET)

    response = requests.post(API_ENDPOINT, params=params)
    data = response.json()

    resp = data["aliexpress_affiliate_link_generate_response"]["resp_result"]
    if resp["resp_code"] != 200:
        raise Exception(f"API error: {resp.get('resp_msg', 'unknown')}")

    links = resp["result"]["promotion_links"]["promotion_link"]
    return links[0]["promotion_link"]
```

- [ ] **Step 4: Rodar todos os testes**

```bash
pytest tests/test_aliexpress.py -v
```

Esperado: todos `passed`

- [ ] **Step 5: Commit**

```bash
git add aliexpress.py tests/test_aliexpress.py
git commit -m "feat: implement generate_affiliate_link with SHA256 signing"
```

---

## Task 5: Implementar `bot.py` — /start e /help

**Files:**
- Create: `bot.py`

- [ ] **Step 1: Criar `bot.py` com /start e /help**

```python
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
```

- [ ] **Step 2: Verificar que o arquivo não tem erros de sintaxe**

```bash
python -c "import bot"
```

Esperado: nenhum erro

- [ ] **Step 3: Commit**

```bash
git add bot.py
git commit -m "feat: add /start and /help handlers"
```

---

## Task 6: Implementar /moedas, /super e /relampago

**Files:**
- Modify: `bot.py`

- [ ] **Step 1: Adicionar imports e handlers em `bot.py`**

Adicionar no topo de `bot.py`, após os imports existentes:

```python
from aliexpress import (
    extract_product_id,
    build_product_url,
    generate_affiliate_link,
    SOURCE_MOEDAS,
    SOURCE_SUPER,
    SOURCE_RELAMPAGO,
)
```

Adicionar após `help_command`:

```python
def _get_link_arg(context) -> str | None:
    return context.args[0] if context.args else None


async def moedas(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
        await update.message.reply_text(
            f"⚡️⚡️ Olá, {name}!\n\n"
            f"Seu link de Oferta Relâmpago foi gerado:\n"
            f"👉 {link}"
        )
    except Exception:
        await update.message.reply_text(
            "Ih, algo deu errado por aqui. 😬\n\nTenta de novo em alguns instantes!"
        )
```

- [ ] **Step 2: Verificar sintaxe**

```bash
python -c "import bot"
```

Esperado: nenhum erro

- [ ] **Step 3: Commit**

```bash
git add bot.py
git commit -m "feat: add /moedas, /super, /relampago handlers"
```

---

## Task 7: Implementar /carrinho

**Files:**
- Modify: `bot.py`

- [ ] **Step 1: Adicionar import e handler de /carrinho em `bot.py`**

Adicionar `build_cart_url` nos imports de `aliexpress`:

```python
from aliexpress import (
    extract_product_id,
    build_product_url,
    build_cart_url,
    generate_affiliate_link,
    SOURCE_MOEDAS,
    SOURCE_SUPER,
    SOURCE_RELAMPAGO,
)
```

Adicionar após `relampago`:

```python
async def carrinho(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
```

- [ ] **Step 2: Verificar sintaxe**

```bash
python -c "import bot"
```

Esperado: nenhum erro

- [ ] **Step 3: Commit**

```bash
git add bot.py
git commit -m "feat: add /carrinho handler"
```

---

## Task 8: Implementar /promo e entry point

**Files:**
- Modify: `bot.py`

- [ ] **Step 1: Adicionar handler /promo e `main()` em `bot.py`**

Adicionar após `carrinho`:

```python
async def promo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
```

- [ ] **Step 2: Verificar sintaxe completa**

```bash
python -c "import bot"
```

Esperado: nenhum erro

- [ ] **Step 3: Rodar todos os testes**

```bash
pytest tests/ -v
```

Esperado: todos `passed`

- [ ] **Step 4: Commit**

```bash
git add bot.py
git commit -m "feat: add /promo handler and main entry point"
```

---

## Task 9: Teste manual end-to-end

**Files:** nenhum — apenas validação

- [ ] **Step 1: Iniciar o bot**

```bash
source venv/bin/activate
python bot.py
```

Esperado: `Application started` sem erros

- [ ] **Step 2: Testar /start no Telegram**

Abrir @DescontosdoRyu_bot e enviar `/start`.

Esperado:
```
Olá, @seuusername 👊🏻

Bem-vindo ao @DescontosdoRyu_bot!

Aqui você transforma qualquer link do AliExpress no maior desconto disponível — via Moedas, Cupons e Ofertas Especiais.

Digite /help para ver todos os comandos.
```

- [ ] **Step 3: Testar /help e /help moedas**

Enviar `/help` e depois `/help moedas`.

Esperado: lista de comandos e depois detalhes do /moedas.

- [ ] **Step 4: Testar /moedas com link real**

```
/moedas https://pt.aliexpress.com/item/1005007058480412.html
```

Esperado: link de afiliado gerado com `sourceType=620`.

- [ ] **Step 5: Testar /super, /relampago, /carrinho, /promo**

Testar cada comando com um link real do AliExpress.

- [ ] **Step 6: Testar erros**

Enviar `/moedas` sem link e `/moedas https://google.com`.

Esperado: mensagens de erro amigáveis em PT-BR.

- [ ] **Step 7: Commit final**

```bash
git add .
git commit -m "feat: bot de descontos AliExpress completo"
```
