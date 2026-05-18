import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)

# ============================================================
# CONFIGURACION - CAMBIA ESTOS VALORES
# ============================================================
BOT_TOKEN = "8065219217:AAEbbyolKca5tvV59QtrXdYQrbyOlbNdG40"
CHANNEL_ID = "@ConfesionesSecretasPeru"
ADMIN_ID = 1472312557
# ============================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

confesiones_pendientes = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤫 *Bienvenido a Confesiones Secretas Perú*\n\n"
        "Este es un espacio seguro y anónimo.\n\n"
        "✍️ Escribe tu confesión y la publicaremos en el canal de forma completamente anónima.\n\n"
        "📌 *Reglas:*\n"
        "• Sin juicios\n"
        "• Sin atacar a personas\n"
        "• Solo apoyo y respeto\n\n"
        "🆘 Si estás en crisis llama al *113 opción 5* (salud mental gratuita Perú)",
        parse_mode="Markdown"
    )

async def recibir_confesion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    texto = update.message.text

    # Guardar confesion pendiente
    confesiones_pendientes[user_id] = texto

    # Enviar al admin para aprobar
    keyboard = [
        [
            InlineKeyboardButton("✅ Publicar", callback_data=f"aprobar_{user_id}"),
            InlineKeyboardButton("❌ Rechazar", callback_data=f"rechazar_{user_id}"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"📨 *Nueva confesión recibida:*\n\n_{texto}_",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

    await update.message.reply_text(
        "✅ Tu confesión fue enviada.\n\n"
        "Será revisada y publicada de forma anónima en el canal. 🙏"
    )

async def manejar_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    accion, user_id_str = data.split("_", 1)
    user_id = int(user_id_str)

    if user_id not in confesiones_pendientes:
        await query.edit_message_text("⚠️ Esta confesión ya fue procesada.")
        return

    texto = confesiones_pendientes.pop(user_id)

    if accion == "aprobar":
        await context.bot.send_message(
            chat_id=CHANNEL_ID,
            text=f"🤫 *Confesión anónima:*\n\n{texto}",
            parse_mode="Markdown"
        )
        await query.edit_message_text(f"✅ Publicada en el canal:\n\n_{texto}_", parse_mode="Markdown")
        await context.bot.send_message(
            chat_id=user_id,
            text="🎉 Tu confesión fue publicada en el canal de forma anónima. ❤️"
        )
    elif accion == "rechazar":
        await query.edit_message_text(f"❌ Rechazada:\n\n_{texto}_", parse_mode="Markdown")
        await context.bot.send_message(
            chat_id=user_id,
            text="Lo sentimos, tu confesión no pudo ser publicada. Por favor revisa las reglas del canal."
        )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(manejar_decision))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_confesion))
    logger.info("Bot iniciado...")
    app.run_polling()

if __name__ == "__main__":
    main()
