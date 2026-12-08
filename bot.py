import os
import sqlite3
from pathlib import Path

from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, ContextTypes

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DB_PATH", str(BASE_DIR / "maxx_achados.db")))
TOKEN = os.getenv("BOT_TOKEN")

CATEGORIAS = [
    "Casa e decoração", "Cozinha", "Organização", "Eletrônicos",
    "Celulares e acessórios", "Beleza", "Ferramentas", "Brinquedos",
    "Moda", "Calçados", "Pet", "Esporte e fitness", "Automotivo",
    "Bebês e crianças", "Papelaria", "Jardim e lazer"
]

def preparar_banco():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                plataforma TEXT NOT NULL,
                preco REAL,
                link TEXT UNIQUE,
                categoria TEXT,
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛍️ Bem-vindo ao Maxx.Achados!\n\n"
        "Seu bot de organização de ofertas está funcionando.\n"
        "Digite /ajuda para ver os comandos."
    )

async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 COMANDOS DO MAXX.ACHADOS\n\n"
        "/ofertas - Ver produtos cadastrados\n"
        "/shopee - Ver produtos da Shopee\n"
        "/mercadolivre - Ver produtos do Mercado Livre\n"
        "/categorias - Ver categorias\n"
        "/catalogo - Ver catálogo completo\n"
        "/registrar - Cadastrar produto\n"
        "/listar - Listar últimos produtos\n"
        "/ajuda - Ajuda"
    )

async def catalogo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = "🛍️ CATÁLOGO MAXX.ACHADOS\n\n" + "\n".join(f"• {c}" for c in CATEGORIAS)
    await update.message.reply_text(texto)

async def registrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.partition(" ")[2].strip()
    partes = [p.strip() for p in texto.split(";")]
    if len(partes) != 5:
        await update.message.reply_text(
            "Use este formato:\n\n"
            "/registrar Produto; Plataforma; Preço; Link; Categoria\n\n"
            "Exemplo:\n"
            "/registrar Garrafa; Shopee; 59,90; https://exemplo.com; Cozinha"
        )
        return

    titulo, plataforma, preco_texto, link, categoria = partes
    try:
        preco = float(preco_texto.replace(",", "."))
    except ValueError:
        await update.message.reply_text("Preço inválido. Exemplo: 59,90")
        return

    try:
        with sqlite3.connect(DB_PATH) as conexao:
            conexao.execute(
                """INSERT INTO produtos (titulo, plataforma, preco, link, categoria)
                   VALUES (?, ?, ?, ?, ?)""",
                (titulo, plataforma, preco, link, categoria)
            )
        await update.message.reply_text(
            f"✅ Produto cadastrado!\n\nProduto: {titulo}\n"
            f"Plataforma: {plataforma}\nPreço: R$ {preco:.2f}\nCategoria: {categoria}"
        )
    except sqlite3.IntegrityError:
        await update.message.reply_text("⚠️ Esse link já está cadastrado.")

async def listar_produtos(update: Update, plataforma=None):
    with sqlite3.connect(DB_PATH) as conexao:
        if plataforma:
            produtos = conexao.execute(
                """SELECT titulo, plataforma, preco, link FROM produtos
                   WHERE plataforma LIKE ? ORDER BY id DESC LIMIT 10""",
                (f"%{plataforma}%",)
            ).fetchall()
        else:
            produtos = conexao.execute(
                """SELECT titulo, plataforma, preco, link FROM produtos
                   ORDER BY id DESC LIMIT 10"""
            ).fetchall()

    if not produtos:
        await update.message.reply_text("Nenhum produto encontrado.")
        return

    linhas = ["🛍️ PRODUTOS CADASTRADOS\n"]
    for titulo, loja, preco, link in produtos:
        preco_txt = f"R$ {preco:.2f}" if preco is not None else "Não informado"
        linhas.append(f"📦 {titulo}\nLoja: {loja}\nPreço: {preco_txt}\nLink: {link or 'Não informado'}\n")
    await update.message.reply_text("\n".join(linhas), disable_web_page_preview=True)

async def listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await listar_produtos(update)

async def ofertas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await listar_produtos(update)

async def shopee(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await listar_produtos(update, "Shopee")

async def mercadolivre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await listar_produtos(update, "Mercado Livre")

def main():
    if not TOKEN:
        raise RuntimeError("A variável BOT_TOKEN não foi configurada no Render.")
    preparar_banco()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ajuda", ajuda))
    app.add_handler(CommandHandler("catalogo", catalogo))
    app.add_handler(CommandHandler("categorias", catalogo))
    app.add_handler(CommandHandler("registrar", registrar))
    app.add_handler(CommandHandler("listar", listar))
    app.add_handler(CommandHandler("ofertas", ofertas))
    app.add_handler(CommandHandler("shopee", shopee))
    app.add_handler(CommandHandler("mercadolivre", mercadolivre))
    app.bot_data["commands"] = [
        BotCommand("start", "Iniciar bot"),
        BotCommand("ofertas", "Ver produtos"),
        BotCommand("shopee", "Produtos da Shopee"),
        BotCommand("mercadolivre", "Produtos do Mercado Livre"),
        BotCommand("categorias", "Ver categorias"),
        BotCommand("catalogo", "Ver catálogo"),
        BotCommand("registrar", "Cadastrar produto"),
        BotCommand("listar", "Listar produtos"),
        BotCommand("ajuda", "Ajuda"),
    ]
    app.post_init = lambda application: application.bot.set_my_commands(application.bot_data["commands"])
    print("MAXX.ACHADOS iniciando...")
    app.run_polling()

if __name__ == "__main__":
    main()
