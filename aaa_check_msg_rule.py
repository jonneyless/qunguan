import threading
import time

from lib import db_redis, db
import net
import assist
import math
from assist import get_current_time, get_username_by_text


usernames_official = [
    "gqbaobei_bot",
    "hwdb",
    "qunguan",
]

def main(data):
    title = data["title"]
    group_tg_id = data["chat_id"]
    text = data["text"]
    flag = 2
    
    if "flag" in data:
        flag = int(data["flag"])

    if flag != 2:
        return
    
    usernames_temp = get_username_by_text(text)
    usernames = []
    
    for username in usernames_temp:
        if username not in usernames_official:
            usernames.append(username)
            
    if len(usernames) > 0:
        for username in usernames:
            temp = db.admin_one_username(group_tg_id, username)
            if temp is None:
                official_username = db.official_username_one(username)
                if official_username is None:
                    text_show3 = title
                    text_show3 += "\n"
                    text_show3 += "群简介中出现非本群管理：@%s!" % username
                    
                    net.notice_admin({
                        "group_tg_id": group_tg_id,
                        "type": 8,
                        "remark": text_show3,
                        "created_at": assist.get_current_time(),
                    })
    
    
def single():
    data = db_redis.msg_rule_get()

    if data is not None:
        main(data)


if __name__ == '__main__':
    while True:
        data = db_redis.msg_rule_get()
        
        if data is None:
            print("sleep 60")
            time.sleep(60)
        else:
            main(data)
            
            