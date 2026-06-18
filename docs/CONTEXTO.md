# Bot Descontos — Contexto do Projeto

## O que é

Bot do Telegram `@DescontosdoRyu_bot` que transforma links do AliExpress em links de afiliado com desconto máximo. Cada comando gera um link curto via API do AliExpress e loga no Discord via webhook.

---

## Infraestrutura

| Item | Detalhe |
|------|---------|
| **Servidor** | Oracle Cloud Always Free — VM.Standard.E2.1.Micro (1 vCPU, 1GB RAM) |
| **IP público** | `64.181.179.203` |
| **Região** | sa-saopaulo-1 (Brazil East) |
| **OS** | Ubuntu 24.04 Minimal |
| **Usuário SSH** | `ubuntu` |
| **Chave SSH** | `~/Desktop/ssh-key-2026-06-17.key` (Mac local) |
| **Custo** | R$ 0,00 — Always Free permanente |

---

## Estrutura de arquivos

```
bot-descontos/
├── bot.py              # Entry point — handlers do Telegram
├── aliexpress.py       # API do AliExpress (geração de links afiliado)
├── discord_log.py      # Webhook do Discord
├── requirements.txt    # Dependências Python
├── .env                # Credenciais (não commitado no GitHub)
└── docs/
    └── CONTEXTO.md     # Este arquivo
```

---

## Variáveis de ambiente (.env)

```
TELEGRAM_TOKEN=         # Token do @DescontosdoRyu_bot (BotFather)
ALI_APP_KEY=536960      # Chave da API AliExpress Portals
ALI_APP_SECRET=         # Secret para assinar requisições (HMAC-SHA256)
ALI_TRACKING_ID=telegram_bot   # ID de rastreamento de afiliado
DISCORD_WEBHOOK_URL=    # Webhook do canal Discord de logs
```

> No servidor Oracle, as variáveis estão definidas diretamente no arquivo de serviço do systemd em `/etc/systemd/system/bot-descontos.service` via `Environment=`.

---

## Comandos do bot

| Comando | Descrição | sourceType |
|---------|-----------|------------|
| `/start` | Boas-vindas | — |
| `/help` | Lista de comandos (aceita `/help moedas` etc.) | — |
| `/moedas [link]` | Link com desconto máximo em Moedas | 620 |
| `/super [link]` | Link de Super Oferta | 562 |
| `/relampago [link]` | Link de Oferta Relâmpago | 561 |
| `/carrinho [link]` | 3 links do carrinho com Moedas | 620/562/561 |
| `/promo [link]` | Gera os 3 tipos de uma vez | 620/562/561 |

Todos os comandos apagam a mensagem original do usuário após processar.

---

## API do AliExpress

- **Endpoint:** `https://api-sg.aliexpress.com/sync`
- **Método:** `aliexpress.affiliate.link.generate`
- **Assinatura:** HMAC-SHA256 (não SHA256 simples)
  - Ordena params alfabeticamente
  - Concatena `key+value`
  - Assina com `hmac.new(secret, params, sha256)`
- **Request:** POST com params no body (`data=`, não `params=`)
- **Atenção:** se o produto retornar `"message"` sem `"promotion_link"` na resposta, significa que o produto não pode ser promovido naquele país.

---

## Discord Webhook

Arquivo `discord_log.py` — função `log_link(command, user, original_url, generated_links)`.

Envia embed formatado com:
- Título com ícone + comando
- Usuário do Telegram
- Link original enviado
- Link(s) gerado(s)
- Timestamp UTC
- Cor diferente por tipo (moedas=laranja, super=amarelo, relampago=vermelho, carrinho=azul, promo=roxo)

Se o Discord estiver fora, o erro é silenciado — o bot não para.

---

## Serviço systemd (Oracle)

Arquivo: `/etc/systemd/system/bot-descontos.service`

Reinicia automaticamente se cair (`Restart=always`, `RestartSec=5`). Inicia junto com o servidor.

---

## Como atualizar o bot

### 1. Editar código localmente (Mac)

Edita os arquivos em `~/bot-descontos/`.

### 2. Enviar para o servidor

```bash
scp -i ~/Desktop/ssh-key-2026-06-17.key ~/bot-descontos/bot.py ubuntu@64.181.179.203:/home/ubuntu/bot-descontos/bot.py
```

Se editar outros arquivos, troca `bot.py` pelo nome correto (ex: `aliexpress.py`, `discord_log.py`).

### 3. Reiniciar o serviço

```bash
ssh -i ~/Desktop/ssh-key-2026-06-17.key ubuntu@64.181.179.203 "sudo systemctl restart bot-descontos"
```

### 4. Verificar se está rodando

```bash
ssh -i ~/Desktop/ssh-key-2026-06-17.key ubuntu@64.181.179.203 "sudo systemctl status bot-descontos --no-pager"
```

### 5. Ver logs em tempo real

```bash
ssh -i ~/Desktop/ssh-key-2026-06-17.key ubuntu@64.181.179.203 "sudo journalctl -u bot-descontos -f"
```

---

## Repositório GitHub

- **URL:** `https://github.com/RyuHigashi/bot-descontos`
- **Branch principal:** `master`
- O `.env` está no `.gitignore` — nunca é commitado
- Após editar, commitar e fazer push atualiza o histórico mas **não faz deploy automático** — precisa do `scp` + `restart` acima

---

## Dependências

```
python-telegram-bot==22.8
python-dotenv==1.2.2
requests==2.34.2
```

Instalar no servidor:
```bash
pip3 install -r requirements.txt --break-system-packages
```

---

## Histórico de decisões importantes

- **HMAC-SHA256 vs SHA256:** A API do AliExpress exige HMAC-SHA256 (secret como chave), não SHA256 simples com secret concatenado. Trocar isso causou `IncompleteSignature`.
- **`data=` vs `params=`:** O request deve usar `data=params` (body), não `params=params` (query string).
- **launchd no Mac:** Apresentava erro de DNS (`[Errno 8] nodename nor servname provided`) porque iniciava antes da rede estar pronta. Solução: migrar para Oracle Cloud.
- **EnvironmentFile no systemd:** Não funciona bem com URLs longas com caracteres especiais. Solução: usar `Environment=` diretamente no service file.
