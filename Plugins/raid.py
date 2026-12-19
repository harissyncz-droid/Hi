import asyncio
import os
import random
import html as html_lib
from telethon import events
from utils import get_user_settings, send_inverted_msg, get_target_reply_id

NORMAL_TEXT = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
FONTS_DICT = {
    'outline': '𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ',
    'bold': '𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭',
    'script': '𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩',
    'square': '🄰🄱🄲🄳🄴🄵🄶🄷🄸🄹🄺🄻🄼🄽🄾🄿🅀🅁🅂🅃🅄🅅🅆🅇🅈🅉🄰🄱🄲🄳🄴🄵🄶🄷🄸🄹🄺🄻🄼🄽🄾🄿🅀🅁🅂🅃🅄🅅🅆🅇🅈🅉'
}

LEET_MAP = {
    'A': '4', 'B': '8', 'C': '(', 'E': '3',
    'G': '9', 'I': '1', 'O': '0', 'S': '5',
    'T': '7', 'Z': '2'
}
RAID_EMOJIS = ['👿', '💜', '🎀', '🍼', '💣', '👊']

def apply_font(text, font_name):
    if font_name in FONTS_DICT:
        return text.translate(str.maketrans(NORMAL_TEXT, FONTS_DICT[font_name]))

    if font_name == 'leet':
        return ''.join(' ' if ch == ' ' else LEET_MAP.get(ch, ch) * 6 for ch in text.upper())

    if font_name == 'emoji':
        out = []
        idx = 0
        for ch in text.upper():
            if ch == ' ':
                out.append(' ')
            else:
                out.append(f"{ch * 6}{RAID_EMOJIS[idx % len(RAID_EMOJIS)]}")
                idx += 1
        return ''.join(out)

    if font_name == 'stretch':
        return ''.join(' ' if ch == ' ' else ch * 6 for ch in text.upper())

    return text

def get_file_msg():
    if os.path.exists("raid_msg.txt"):
        with open("raid_msg.txt", "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                return content
    return "☠️ ғɪʟᴇ ɪs ᴇᴍᴘᴛʏ ᴏʀ ɴᴏᴛ ғᴏᴜɴᴅ! ☠️"

async def send_raid_msg(client, session, raw_text):
    chat = session.get('target_chat')
    if not chat:
        return

    safe_text = html_lib.escape(raw_text.strip())
    reply_id = session.get('target_msg_id')
    target_user = session.get('target_user')

    try:
        if reply_id:
            await client.send_message(chat, safe_text, reply_to=reply_id, parse_mode='html')
        elif target_user:
            tagged = f'<a href="tg://user?id={target_user}">{safe_text}</a>'
            await client.send_message(chat, tagged, parse_mode='html')
        else:
            await client.send_message(chat, safe_text, parse_mode='html')
    except Exception:
        if target_user:
            try:
                session['target_msg_id'] = None
                tagged = f'<a href="tg://user?id={target_user}">{safe_text}</a>'
                await client.send_message(chat, tagged, parse_mode='html')
            except Exception:
                pass

async def run_fontraid(client, uid, font, text):
    session = get_user_settings(uid)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        lines = ["☠️ ғɪʟᴇ ɪs ᴇᴍᴘᴛʏ! ☠️"]

    while session.get('fontraid_active'):
        batch = lines.copy()
        random.shuffle(batch)

        for random_line in batch:
            if not session.get('fontraid_active'):
                break

            styled_text = apply_font(random_line, font)
            final_msg = styled_text
            if session.get('prefix_text'):
                final_msg = f"{session['prefix_text']} {final_msg}"
            if session.get('suffix_text'):
                final_msg = f"{final_msg} {session['suffix_text']}"

            asyncio.create_task(send_raid_msg(client, session, final_msg))
            await asyncio.sleep(session.get('raid_delay', 1.0))

async def run_oneword(client, uid, words_list):
    session = get_user_settings(uid)
    while session.get('oneword_active'):
        for word in words_list:
            if not session.get('oneword_active'):
                break
            final_word = word
            if session.get('prefix_text'):
                final_word = f"{session['prefix_text']} {final_word}"
            if session.get('suffix_text'):
                final_word = f"{final_word} {session['suffix_text']}"

            asyncio.create_task(send_raid_msg(client, session, final_word))
            await asyncio.sleep(session.get('raid_delay', 1.0))

def setup(client, uid):
    # Target naya message kare toh turant reply lock update hoga
    @client.on(events.NewMessage())
    async def live_target_tracker(event):
        session = get_user_settings(uid)
        if not (session.get('fontraid_active') or session.get('oneword_active')):
            return
        if session.get('target_user') and event.sender_id == session['target_user']:
            t_chat = session.get('target_chat_id') or session.get('target_chat')
            if event.chat_id == t_chat:
                session['target_msg_id'] = event.id

    # Target message delete kare toh turant naya dhundega, warna direct mention chalega
    @client.on(events.MessageDeleted())
    async def live_delete_tracker(event):
        session = get_user_settings(uid)
        if not (session.get('fontraid_active') or session.get('oneword_active')):
            return
        if session.get('target_msg_id') in event.deleted_ids:
            session['target_msg_id'] = None
            new_id = await get_target_reply_id(client, session['target_chat'], session['target_user'], None)
            if new_id:
                session['target_msg_id'] = new_id

    @client.on(events.NewMessage())
    async def raid_handler(event):
        # Strict lock: Saved Messages only
        if event.chat_id != uid:
            return

        session = get_user_settings(uid)
        text = event.raw_text.strip()
        cmd = text.lower().split()[0] if text else ""

        # Universal delay command
        if cmd in ['.delay', '!delay', 'delay']:
            parts = text.split(maxsplit=1)
            if len(parts) > 1:
                try:
                    delay = float(parts[1].strip())
                    session['raid_delay'] = delay
                    await event.delete()
                    await send_inverted_msg(event.client, uid, f"<blockquote>✅ <b>ɢʟᴏʙᴀʟ sᴘᴇᴇᴅ sᴇᴛ ᴛᴏ:</b> <code>{delay}s</code></blockquote>")
                except ValueError:
                    await event.delete()
                    await send_inverted_msg(event.client, uid, "<blockquote>❌ <b>ɪɴᴠᴀʟɪᴅ sᴘᴇᴇᴅ!</b> ᴜsᴇ ɴᴜᴍʙᴇʀs ʟɪᴋᴇ <code>0.1</code>, <code>0.5</code>, <code>2.0</code></blockquote>")
            return

        # Font raid
        if cmd in ['.fontraid', '!fontraid', 'fontraid']:
            parts = text.split(maxsplit=2)
            if len(parts) >= 3:
                font_name = parts[1].lower()
                raw_link = parts[2].strip().replace("https://t.me/", "").replace("@", "")
                raid_text = get_file_msg()

                if "/" in raw_link:
                    split_data = raw_link.split("/")
                    if split_data[0] == "c":
                        session['target_chat'] = int("-100" + split_data[1])
                        session['target_msg_id'] = int(split_data[2])
                    else:
                        chat_part = split_data[0]
                        session['target_chat'] = int(chat_part) if chat_part.lstrip('-').isdigit() else chat_part
                        session['target_msg_id'] = int(split_data[1])
                    try:
                        msg_obj = await event.client.get_messages(session['target_chat'], ids=session['target_msg_id'])
                        session['target_user'] = msg_obj.sender_id if msg_obj and getattr(msg_obj, 'sender_id', None) else None
                        session['target_chat_id'] = msg_obj.chat_id if msg_obj else session['target_chat']
                    except Exception:
                        session['target_user'] = None
                        session['target_chat_id'] = session['target_chat']
                else:
                    session['target_chat'] = int(raw_link) if raw_link.lstrip('-').isdigit() else raw_link
                    session['target_chat_id'] = session['target_chat']
                    session['target_msg_id'] = None
                    session['target_user'] = None

                session['fontraid_active'] = True
                if session.get('fontraid_task'):
                    session['fontraid_task'].cancel()
                session['fontraid_task'] = asyncio.create_task(run_fontraid(event.client, uid, font_name, raid_text))

                await event.delete()
                await send_inverted_msg(
                    event.client,
                    uid,
                    f"<blockquote>🚀 <b>ғᴏɴᴛʀᴀɪᴅ sᴛᴀʀᴛᴇᴅ!</b>\n🔠 <b>ғᴏɴᴛ:</b> <code>{font_name}</code>\n⚡ <b>sᴘᴇᴇᴅ:</b> <code>{session.get('raid_delay', 1.0)}s</code></blockquote>"
                )
            else:
                await event.delete()
                await send_inverted_msg(
                    event.client,
                    uid,
                    "<blockquote>❌ <b>ᴜsᴀɢᴇ:</b> <code>.fontraid [font] [link]</code>\n🔠 <b>ғᴏɴᴛs:</b> <code>outline</code>, <code>bold</code>, <code>script</code>, <code>square</code>, <code>leet</code>, <code>emoji</code>, <code>stretch</code></blockquote>"
                )
            return

        if cmd in ['.stopfontraid', '!stopfontraid', 'stopfontraid']:
            session['fontraid_active'] = False
            if session.get('fontraid_task'):
                session['fontraid_task'].cancel()
            await event.delete()
            await send_inverted_msg(event.client, uid, "<blockquote>🛑 <b>ғᴏɴᴛʀᴀɪᴅ sᴛᴏᴘᴘᴇᴅ sɪʟᴇɴᴛʟʏ!</b></blockquote>")
            return

        # Oneword
        if cmd in ['.oneword', '!oneword', 'oneword']:
            parts = text.split(maxsplit=2)
            if len(parts) == 3:
                raw_link = parts[1].strip().replace("https://t.me/", "").replace("@", "")
                words_list = parts[2].strip().split()

                if "/" in raw_link:
                    split_data = raw_link.split("/")
                    if split_data[0] == "c":
                        session['target_chat'] = int("-100" + split_data[1])
                        session['target_msg_id'] = int(split_data[2])
                    else:
                        chat_part = split_data[0]
                        session['target_chat'] = int(chat_part) if chat_part.lstrip('-').isdigit() else chat_part
                        session['target_msg_id'] = int(split_data[1])
                    try:
                        msg_obj = await event.client.get_messages(session['target_chat'], ids=session['target_msg_id'])
                        session['target_user'] = msg_obj.sender_id if msg_obj and getattr(msg_obj, 'sender_id', None) else None
                        session['target_chat_id'] = msg_obj.chat_id if msg_obj else session['target_chat']
                    except Exception:
                        session['target_user'] = None
                        session['target_chat_id'] = session['target_chat']
                else:
                    session['target_chat'] = int(raw_link) if raw_link.lstrip('-').isdigit() else raw_link
                    session['target_chat_id'] = session['target_chat']
                    session['target_msg_id'] = None
                    session['target_user'] = None

                session['oneword_active'] = True
                if session.get('oneword_task'):
                    session['oneword_task'].cancel()
                session['oneword_task'] = asyncio.create_task(run_oneword(event.client, uid, words_list))

                await event.delete()
                await send_inverted_msg(
                    event.client,
                    uid,
                    f"<blockquote>🚀 <b>ᴏɴᴇᴡᴏʀᴅ sᴛᴀʀᴛᴇᴅ!</b>\n🎯 <b>ᴛᴀʀɢᴇᴛ ʟᴏᴄᴋᴇᴅ ғʀᴏᴍ ʟɪɴᴋ!</b>\n⚡ <b>sᴘᴇᴇᴅ:</b> <code>{session.get('raid_delay', 1.0)}s</code></blockquote>"
                )
            else:
                await event.delete()
                await send_inverted_msg(
                    event.client,
                    uid,
                    "<blockquote>❌ <b>ᴍɪssɪɴɢ ᴍᴇssᴀɢᴇ!</b>\n📌 <b>ᴜsᴀɢᴇ:</b> <code>.oneword [link] [text]</code></blockquote>"
                )
            return

        if cmd in ['.stoponeword', '!stoponeword', 'stoponeword']:
            session['oneword_active'] = False
            if session.get('oneword_task'):
                session['oneword_task'].cancel()
            await event.delete()
            await send_inverted_msg(event.client, uid, "<blockquote>🛑 <b>ᴏɴᴇᴡᴏʀᴅ sᴛᴏᴘᴘᴇᴅ sɪʟᴇɴᴛʟʏ!</b></blockquote>")
            return

