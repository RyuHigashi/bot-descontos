#!/bin/bash
launchctl start com.descontosryu.bot
echo "✅ Bot iniciado! Acompanhe os logs abaixo (Ctrl+C para sair):"
echo "─────────────────────────────────────────"
tail -f /Users/ryuhigashi/bot-descontos/bot.log
