import os
import random
import asyncio
from telethon import events
from utils import get_user_settings, send_inverted_msg

def get_reply_lines():
    if os.path.exists("raid_msg.txt"):
        with open("raid_msg.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
            if lines:
                return lines
    return ["☠️ ғɪʟᴇ ᴍᴇ ᴋᴜᴄʜ ɴᴀʜɪ ʜᴀɪ ʏᴀ ғɪʟᴇ ɴᴀʜɪ ʙᴀɴɪ! ☠️"]

def setup(client, uid):
    # 🔥 AUTO-REPLY LISTENER (TARGET MESSAGE KARTE HI REPLY) 🔥
    @client.on(events.NewMessage(incoming=True))
    async def replyraid_listener(event):
        session = get_user_settings(uid)
        if not session.get('replyraid_active'):
            return

        target_user = session.get('replyraid_user')
        target_chat = session.get('replyraid_chat')

        if not target_user or event.sender_id != target_user:
            return

        if target_chat and event.chat_id != target_chat:
            return

        lines = get_reply_lines()
        msg_text = random.choice(lines)

        if session.get('prefix_text'):
            msg_text = f"{session['prefix_text']} {msg_text}"
        if session.get('suffix_text'):
            msg_text = f"{msg_text} {session['suffix_text']}"

        try:
            await asyncio.sleep(session.get('raid_delay', 0.5))
            await event.reply(msg_text.strip())
        except Exception:
            pass

    # 🔥 COMMAND HANDLER (SIRF SAVED MESSAGES ME) 🔥
    @client.on(events.NewMessage(outgoing=True))
    async def replyraid_cmd(event):
        if event.chat_id != uid:
            return

        text = event.raw_text.strip()
        if not text:
            return
        cmd = text.lower().split()[0]
        session = get_user_settings(uid)

        # 🟢 START REPLYRAID 🟢
        if cmd in ['.replyraid', '!replyraid', 'replyraid']:
            parts = text.split(maxsplit=1)

            if len(parts) > 1:
                raw_link = parts[1].strip().replace("https://t.me/", "").replace("@", "")
                if "/" in raw_link:
                    split_data = raw_link.split("/")
                    if split_data[0] == "c":
                        t_chat = int("-100" + split_data[1])
                        t_msg_id = int(split_data[2])
                    else:
                        chat_part = split_data[0]
                        t_chat = int(chat_part) if chat_part.lstrip('-').isdigit() else chat_part
                        t_msg_id = int(split_data[1])
                    try:
                        msg_obj = await event.client.get_messages(t_chat, ids=t_msg_id)
                        session['replyraid_user'] = msg_obj.sender_id if msg_obj else None
                        session['replyraid_chat'] = msg_obj.chat_id if msg_obj else t_chat
                    except Exception:
                        session['replyraid_user'] = None
                        session['replyraid_chat'] = None
                elif raw_link.isdigit():
                    session['replyraid_user'] = int(raw_link)
                    session['replyraid_chat'] = None
            else:
                session['replyraid_user'] = session.get('target_user')
                session['replyraid_chat'] = session.get('target_chat_id') or session.get('target_chat')

            await event.delete()

            if session.get('replyraid_user'):
                session['replyraid_active'] = True
                await send_inverted_msg(
                    event.client,
                    uid,
                    f"<blockquote>⚡ <b>ʀᴇᴘʟʏʀᴀɪᴅ sᴛᴀʀᴛᴇᴅ!</b>\n👤 <b>ᴛᴀʀɢᴇᴛ ɪᴅ:</b> <code>{session['replyraid_user']}</code>\n⏱️ <b>ᴅᴇʟᴀʏ:</b> <code>{session.get('raid_delay', 0.5)}s</code></blockquote>"
                )
            else:
                await send_inverted_msg(
                    event.client,
                    uid,
                    "<blockquote>❌ <b>ᴛᴀʀɢᴇᴛ ɴᴀʜɪ ᴍɪʟᴀ!</b>\n📌 <b>ᴜsᴀɢᴇ:</b> <code>.replyraid [link / user_id]</code></blockquote>"
                )
            return

        # 🔴 STOP REPLYRAID 🔴
        if cmd in ['.stopreplyraid', '!stopreplyraid', 'stopreplyraid']:
            session['replyraid_active'] = False
            session['replyraid_user'] = None
            session['replyraid_chat'] = None
            await event.delete()
            await send_inverted_msg(
                event.client,
                uid,
                "<blockquote>🛑 <b>ʀᴇᴘʟʏʀᴀɪᴅ sᴛᴏᴘᴘᴇᴅ sɪʟᴇɴᴛʟʏ!</b></blockquote>"
            )
            return

