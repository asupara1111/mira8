import discord
from discord.ext import commands
import json
import os

# --- 設定 ---
# Renderの環境変数からトークンを読み込む
TOKEN = os.getenv('DISCORD_TOKEN')

# Botの権限設定
intents = discord.Intents.default()
intents.message_content = True # メッセージの内容を読み取る権限
bot = commands.Bot(command_prefix='!', intents=intents)

DB_FILE = 'entries.json'

# --- データの読み書き関数 ---
def load_data():
    """ファイルから参加者リストを読み込む"""
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_data(data):
    """参加者リストをファイルに保存する"""
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- コマンド ---

@bot.event
async def on_ready():
    print(f'ログインしました: {bot.user.name}')

@bot.command()
async def entry(ctx):
    """!entry: 参加登録"""
    entry_list = load_data()
    user_id = ctx.author.id
    user_name = ctx.author.display_name

    # すでに登録されているかチェック（IDで判定）
    if any(d['id'] == user_id for d in entry_list):
        await ctx.send(f"{user_name}さんは既に登録済みです。")
    else:
        entry_list.append({'id': user_id, 'name': user_name})
        save_data(entry_list)
        num = len(entry_list)
        await ctx.send(f"{user_name}さんの登録を完了しました！（{num}番目）")

@bot.command()
async def cancel(ctx):
    """!cancel: 登録解除"""
    entry_list = load_data()
    user_id = ctx.author.id
    
    # 登録されている人を探す
    new_list = [d for d in entry_list if d['id'] != user_id]
    
    if len(new_list) < len(entry_list):
        save_data(new_list)
        await ctx.send(f"{ctx.author.display_name}さんのエントリーを解除しました。")
    else:
        await ctx.send("登録が見つかりませんでした。")

@bot.command()
async def list(ctx):
    """!list: 参加者一覧を表示"""
    entry_list = load_data()
    if not entry_list:
        await ctx.send("現在、参加者はいません。")
        return

    res = "【大会参加者一覧】\n"
    for i, user_data in enumerate(entry_list, 1):
        res += f"{i}番：{user_data['name']}\n"
    res += f"\n合計：{len(entry_list)}人"
    await ctx.send(res)

@bot.command()
async def reset(ctx):
    """!reset: リストを空にする（管理者用）"""
    if ctx.author.guild_permissions.administrator:
        save_data([])
        await ctx.send("参加者リストをリセットしました。")
    else:
        await ctx.send("このコマンドは管理者のみ実行できます。")

# Botの起動
bot.run(TOKEN)