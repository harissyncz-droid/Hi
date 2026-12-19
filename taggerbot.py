import asyncio
import json
import os
import importlib
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError

from utils import send_inverted_msg

API_ID = 31094386
API_HASH = "b1a13336f6793233aa9eebb0cf01f476"
BOT_TOKEN = "8879588395:AAET4WAdZWhygYBUx1mznYzH9iJ-cCnpanw"

manager_bot = TelegramClient('manager_bot', API_ID, API_HASH)
manager_bot.parse_mode = 'html'

hosted_clients = {}
SESSION_FILE = 'saved_sessions.json'

def load_sessions():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE, 'r') as f: return json.load(f)
    return {}

def save_session(user_id, session_string):
    sessions = load_sessions()
    sessions[str(user_id)] = session_string
    with open(SESSION_FILE, 'w') as f: json.dump(sessions, f)

# 🔥 PLUGIN LOADER ENGINE 🔥
async def start_STORM_userbot(user_client, user_id):
    user_client.parse_mode = 'html'
    me = await user_client.get_me()

    if not os.path.exists("plugins"): os.makedirs("plugins")

    loaded_plugins = 0
    for file in os.listdir("plugins"):
        if file.endswith(".py") and not file.startswith("__"):
            plugin_name = file[:-3]
            try:
                module = importlib.import_module(f"plugins.{plugin_name}")
                if hasattr(module, 'setup'):
                    module.setup(user_client, me.id)
                    loaded_plugins += 1
            except Exception as e: print(f"�? Error loading {plugin_name}: {e}")

    print(f"�? Userbot Started for {me.first_name} | 🧩 Plugins Loaded: {loaded_plugins}")

async def startup_saved_clients():
    sessions = load_sessions()
    print(f"🔄 Found {len(sessions)} saved sessions. Auto-starting them...")
    for uid_str, s_string in sessions.items():
        try:
            uid = int(uid_str)
            client = TelegramClient(StringSession(s_string), API_ID, API_HASH)
            await client.connect()
            if await client.is_user_authorized():
                hosted_clients[uid] = client
                asyncio.create_task(start_sniper_userbot(client, uid))
            else: print(f"�? Session for {uid} expired.")
        except Exception as e: print(f"⚠️ Failed to auto-start session {uid_str}: {e}")

@manager_bot.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    await send_inverted_msg(manager_bot, event.chat_id, "<blockquote>🚀 <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ sɴɪᴘᴇʀ ʙᴏᴛ!</b>\nsᴇɴᴅ /ʟᴏɢɪ�? ᴛᴏ sᴛᴀʀ�?.</blockquote>")

@manager_bot.on(events.NewMessage(pattern='/users'))
async def users_handler(event):
    if not hosted_clients:
        await send_inverted_msg(manager_bot, event.chat_id, "<blockquote>🔴 <b>ɴ�? ᴜsᴇʀs ᴀʀ�? ᴄᴜʀʀᴇɴᴛʟʏ ʜᴏsᴛᴇ�?.</b></blockquote>")
        return
    msg = "<blockquote>👥 <b>ᴀᴄᴛɪᴠᴇ ʜᴏsᴛᴇ�? ᴀᴄᴄᴏᴜɴᴛs:</b>\n\n"
    for count, (uid, client) in enumerate(hosted_clients.items(), 1):
        try:
            me = await client.get_me()
            name = me.first_name if me.first_name else "Unknown"
            msg += f"🔸 <b>{count}.</b> {name} (<code>{uid}</code>)\n"
        except Exception: msg += f"🔸 <b>{count}.</b> <i>Session Error</i> (<code>{uid}</code>)\n"
    await send_inverted_msg(manager_bot, event.chat_id, f"{msg}\n📊 <b>ᴛᴏᴛᴀʟ ᴀᴄᴛɪᴠᴇ:</b> {len(hosted_clients)}</blockquote>")

@manager_bot.on(events.NewMessage(pattern='/login'))
async def login_handler(event):
    chat = event.chat_id
    user_id = event.sender_id
    if user_id in hosted_clients:
        await send_inverted_msg(manager_bot, chat, "<blockquote>⚠️ <b>ʏᴏᴜʀ ʙᴏᴛ ɪs ᴀʟʀᴇᴀᴅ�? ʜᴏsᴛᴇ�?!</b></blockquote>")
        return

    async with manager_bot.conversation(chat) as conv:
        try:
            await send_inverted_msg(manager_bot, chat, "<blockquote>📱 <b>sᴇɴᴅ ʏᴏᴜʀ ᴛᴇʟᴇɢʀᴀ�? ɴᴜᴍʙᴇʀ:</b></blockquote>")
            phone_number = (await conv.wait_event(events.NewMessage())).raw_text.strip()
            user_client = TelegramClient(StringSession(), API_ID, API_HASH)
            await user_client.connect()

            await send_inverted_msg(manager_bot, chat, "<blockquote>�? <b>sᴇɴᴅɪɴɢ ᴏᴛ�?...</b></blockquote>")
            await user_client.send_code_request(phone_number)

            await send_inverted_msg(manager_bot, chat, "<blockquote>�? <b>ᴏᴛ�? sᴇɴᴛ!</b> sᴇɴᴅ ᴡɪᴛʜ sᴘᴀᴄᴇs (e.g. 1 2 3 4 5)</blockquote>")
            otp_code = (await conv.wait_event(events.NewMessage())).raw_text.replace(" ", "").strip()

            try: await user_client.sign_in(phone_number, otp_code)
            except SessionPasswordNeededError:
                await send_inverted_msg(manager_bot, chat, "<blockquote>🔐 <b>sᴇɴᴅ ʏᴏᴜʀ 2sᴛᴇ�? ᴘᴀssᴡᴏʀ�?:</b></blockquote>")
                pwd = (await conv.wait_event(events.NewMessage())).raw_text.strip()
                await user_client.sign_in(password=pwd)

            # 🔥 FIX: SESSION STRING PRINT 🔥
            session_string = user_client.session.save()
            save_session(user_id, session_string)
            hosted_clients[user_id] = user_client
            asyncio.create_task(start_sniper_userbot(user_client, user_id))

            msg3 = f"<blockquote>🔑 <b>ʏᴏᴜʀ sᴛʀɪɴɢ sᴇssɪᴏ�?:</b>\n\n<code>{session_string}</code>\n\n⚠️ <i>ᴋᴇᴇᴘ ᴛʜɪs sᴇᴄʀᴇᴛ! ᴅᴏ ɴᴏᴛ sʜᴀʀ�? ɪ�?.</i></blockquote>"
            await send_inverted_msg(manager_bot, chat, msg3)

            await send_inverted_msg(manager_bot, chat, "<blockquote>🎉 <b>ʟᴏɢɪ�? sᴜᴄᴄᴇssғᴜ�? & sᴀᴠᴇ�?!</b> ᴜsᴇʀʙᴏᴛ ʜᴏsᴛᴇ�? 24/7.</blockquote>")
        except Exception as e:
            await send_inverted_msg(manager_bot, chat, f"<blockquote>�? <b>ᴇʀʀᴏʀ:</b> <code>{e}</code></blockquote>")

@manager_bot.on(events.NewMessage(pattern='/logout'))
async def logout_handler(event):
    if event.sender_id in hosted_clients:
        try: await hosted_clients[event.sender_id].log_out()
        except: pass
        del hosted_clients[event.sender_id]
        sessions = load_sessions()
        if str(event.sender_id) in sessions:
            del sessions[str(event.sender_id)]
            with open(SESSION_FILE, 'w') as f: json.dump(sessions, f)
        await send_inverted_msg(manager_bot, event.chat_id, "<blockquote>�? <b>ʟᴏɢɢᴇ�? ᴏᴜ�?!</b></blockquote>")
    else: await send_inverted_msg(manager_bot, event.chat_id, "<blockquote>�? <b>ɴᴏᴛ ʟᴏɢɢᴇ�? ɪɴ!</b></blockquote>")

print("🤖 Premium Plugin Bot Started...")
manager_bot.start(bot_token=BOT_TOKEN)
manager_bot.loop.run_until_complete(startup_saved_clients())
manager_bot.run_until_disconnected()

