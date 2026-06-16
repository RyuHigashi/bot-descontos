# Design: Bot de Descontos AliExpress (@DescontosdoRyu_bot)

## Visão Geral

Bot Telegram que recebe links do AliExpress e gera links de afiliado com desconto. Usa a API oficial de afiliados do AliExpress (endpoint `api-sg.aliexpress.com/sync`) com assinatura SHA256 HMAC.

## Arquivos

### `aliexpress.py`

Responsável por toda interação com a API do AliExpress.

**Constantes:**
```
SOURCE_MOEDAS   = 620
SOURCE_SUPER    = 562
SOURCE_RELAMPAGO = 561
API_ENDPOINT = "https://api-sg.aliexpress.com/sync"
```

**Funções:**

`extract_product_id(url) -> str | None`
- Extrai o productId de URLs do AliExpress via regex
- Suporta formatos: `/item/123.html`, `/i/123.html`
- Retorna `None` se não encontrar

`build_product_url(product_id, source_type) -> str`
- Monta `https://pt.aliexpress.com/i/{product_id}.html?sourceType={source_type}`

`generate_affiliate_link(url, promotion_link_type=0) -> str`
- Assina a requisição com SHA256 HMAC:
  ```
  sign_str = APP_SECRET + "".join(f"{k}{v}" for k, v in sorted(params.items())) + APP_SECRET
  sign = sha256(sign_str.encode()).hexdigest().upper()
  ```
- Chama `aliexpress.affiliate.link.generate` com:
  - `source_values`: URL a converter
  - `promotion_link_type`: 0 (link completo) ou 2 (link curto)
  - `tracking_id`: ALI_TRACKING_ID
  - `app_key`, `timestamp`, `sign_method=sha256`, `sign`
- Retorna o link de afiliado gerado
- Lança exceção com mensagem em PT-BR em caso de erro

### `bot.py`

Responsável pela lógica do Telegram. Usa `python-telegram-bot 22.8` com handlers assíncronos.

**Handlers:**

`/start`
- Mensagem de boas-vindas em PT-BR com lista resumida de comandos

`/help`
- Lista completa de comandos com descrição em PT-BR

`/moedas [link]`
1. Valida que o usuário forneceu um link
2. Extrai productId → se inválido, retorna mensagem de erro amigável
3. Monta URL com `sourceType=620`
4. Chama `generate_affiliate_link(url, promotion_link_type=0)`
5. Retorna link formatado

`/super [link]`
- Mesmo fluxo do `/moedas`, com `sourceType=562`

`/relampago [link]`
- Mesmo fluxo, com `sourceType=561` e `promotion_link_type=2` (link curto)

`/carrinho [link]`
1. Valida que o usuário forneceu um link de carrinho
2. Chama `generate_affiliate_link` 3× com o link do carrinho + `extraParams={"channelInfo":{"sourceType":"620/562/561"}}` adicionado à URL
3. Retorna os 3 links com instrução "Verifique qual ficou mais barato"

`/promo [link]`
1. Extrai productId
2. Gera link de moedas (`sourceType=620`)
3. Gera link de super (`sourceType=562`)
4. Gera link de relâmpago (`sourceType=561`, curto)
5. Retorna os 3 links de uma vez

**Tratamento de erros (todos os handlers):**
- Comando sem link → instrução de uso em PT-BR
- Link sem productId válido → "Link inválido. Envie um link de produto do AliExpress."
- Erro na API → "Não foi possível gerar o link. Tente novamente."

**Carregamento de configuração:**
- `python-dotenv` carrega `.env` na inicialização
- Variáveis: `TELEGRAM_TOKEN`, `ALI_APP_KEY`, `ALI_APP_SECRET`, `ALI_TRACKING_ID`

## Fluxo de Dados

```
Usuário → /comando [link]
    → bot.py extrai productId
    → aliexpress.py monta URL com sourceType
    → aliexpress.py assina e chama API
    → API retorna link de afiliado
    → bot.py formata e envia mensagem
```

## Formato das Mensagens

`/start`:
```
Olá, {usuario} 👊🏻

Bem-vindo ao @DescontosdoRyu_bot!

Aqui você transforma qualquer link do AliExpress no maior desconto disponível — via Moedas, Cupons e Ofertas Especiais.

Digite /help para ver todos os comandos.
```

`/help`:
```
📋 Comandos disponíveis:

Exemplo de uso: /moedas https://pt.aliexpress.com/item/...

/carrinho [link] — Gera link com maior desconto de Moedas em todos os itens do carrinho
/moedas [link] — Gera link com o maior desconto disponível em Moedas do AliExpress
/promo [link] — Gera TODOS os links de desconto de uma vez só
/relampago [link] — Gera link de Oferta Relâmpago do AliExpress
/super [link] — Gera link de Super Ofertas do AliExpress

───────────────────────
💡 Para detalhes de um comando: /help [comando]
Exemplo: /help moedas
```

`/help moedas`:
```
🪙 /moedas [link]

Gera um link do produto com o maior desconto disponível em Moedas do AliExpress.

As Moedas são acumuladas diariamente e podem dar até 24% de desconto no produto.

Exemplo:
/moedas https://pt.aliexpress.com/item/...
```

`/help super`:
```
⭐️ /super [link]

Gera um link de Super Oferta do produto no AliExpress.

Exemplo:
/super https://pt.aliexpress.com/item/...
```

`/help relampago`:
```
⚡️ /relampago [link]

Gera um link de Oferta Relâmpago do produto no AliExpress.

Exemplo:
/relampago https://pt.aliexpress.com/item/...
```

`/help carrinho`:
```
🔗 /carrinho [link]

Gera 3 links do seu carrinho com diferentes descontos de Moedas disponíveis.

Verifique qual dos 3 links ficou mais barato antes de finalizar a compra.

Exemplo:
/carrinho https://www.aliexpress.com/p/trade/confirm.html?...
```

`/help promo`:
```
🎁 /promo [link]

Gera todos os links de desconto do produto de uma vez só: Moedas, Super Oferta e Oferta Relâmpago.

Exemplo:
/promo https://pt.aliexpress.com/item/...
```

`/moedas`:
```
🪙 Olá, {usuario}!

Seu link com desconto máximo em Moedas foi gerado:
👉 https://pt.aliexpress.com/i/...

💡 As Moedas podem dar até 24% de desconto no produto!
```

`/super`:
```
⭐️ Olá, {usuario}!

Seu link de Super Oferta foi gerado:
👉 https://pt.aliexpress.com/i/...
```

`/relampago`:
```
⚡️⚡️ Olá, {usuario}!

Seu link de Oferta Relâmpago foi gerado:
👉 https://s.click.aliexpress.com/e/_xxx
```

`/carrinho`:
```
🔗💰 Olá, {usuario}!

Links com desconto de Moedas no carrinho gerados:

Link 1 - https://s.click.aliexpress.com/e/_xxx
Link 2 - https://s.click.aliexpress.com/e/_xxx
Link 3 - https://s.click.aliexpress.com/e/_xxx

💡 Verifique qual link ficou mais barato antes de finalizar a compra!
```

`/promo`:
```
🎁 Olá, {usuario}!

Todos os seus links de desconto foram gerados:

🪙 Moedas: https://pt.aliexpress.com/i/...
⭐️ Super: https://pt.aliexpress.com/i/...
⚡️ Relâmpago: https://s.click.aliexpress.com/e/_xxx
```

**Erro — comando sem link:**
```
Opa, {usuario}! 😅 Você esqueceu de enviar o link.

Tenta assim:
/moedas https://pt.aliexpress.com/item/...
```

**Erro — link inválido:**
```
Hmm, não consegui reconhecer esse link. 🤔

Certifique-se de enviar um link válido do AliExpress e tente novamente!
```

**Erro — falha na API:**
```
Ih, algo deu errado por aqui. 😬

Tenta de novo em alguns instantes!
```

## Credenciais

Carregadas do `.env`, nunca expostas em logs ou mensagens de erro:
- `TELEGRAM_TOKEN`
- `ALI_APP_KEY=536960`
- `ALI_APP_SECRET`
- `ALI_TRACKING_ID=telegram_bot`
