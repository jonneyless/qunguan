import asyncio
import time
import net

from lib import db_redis
from config import token_gongquntjbot, notice_group_tg_id_at_official
from assist import get_bot_url_by_token


async def index(item):
    title = item["title"]
    username = item["username"]
    text = item["text"]
    
    info = title
    info += "\n"
    info += text
    
    net.sendMessageOne(get_bot_url_by_token(token_gongquntjbot), notice_group_tg_id_at_official, info)


if __name__ == '__main__':
    print("aaa_notice_at")
    
    while True:
        item = db_redis.qunguan_at_official_get()
        if item is not None:
            asyncio.run(index(item))
        else:
            time.sleep(60)
            