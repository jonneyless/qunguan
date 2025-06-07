import json
import time

import config
import net
from lib import db
from helpp import get_bot_url
from lib import db_redis
import assist


def main():
    data = db_redis.tgMediaClean_get()
    for key in data.keys():
        datum = json.loads(data[key])
        
        chat_id = datum["chat_id"]
        user_tg_id = datum["user_id"]
        message_id = datum["message_id"]
        
        if int(time.time()) - int(datum['timestamp']) < 3600 * 23:
            # print("wait %s, %s | %s %s %s" % (assist.get_current_time(), assist.timestamp2time(datum["timestamp"]), chat_id, user_tg_id, message_id))
            continue
        
        db_redis.tgMediaClean_del(chat_id, user_tg_id, message_id)
        
        official = db.official_one(user_tg_id)
        if official:
            # print("official | %s %s %s" % (chat_id, user_tg_id, message_id))
            continue
        
        bot_url = get_bot_url(chat_id, 2)

        net.deleteMessageOne(bot_url, chat_id, message_id)
        db.log_delete_save(chat_id, user_tg_id, message_id, "删除群内23小时前的媒体信息", "-1")

        # print("delete %s, %s | %s %s %s" % (assist.get_current_time(), assist.timestamp2time(datum["timestamp"]), chat_id, user_tg_id, message_id))
        
        
if __name__ == '__main__':
    print("cleanMedia...")
    main()

