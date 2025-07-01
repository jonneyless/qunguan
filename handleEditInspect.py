import threading
import time

import config
import net
from lib import db
from lib import db_redis
import assist
import helpp

bot_url = "https://api.telegram.org/bot5737113285:AAFeyv1VZnX48EYlV7uHODbeDeWsVjHw-0U/"
notice_group_tg_id = "-1002434346233"


def checkJz(item):
    group_tg_id = item["group_tg_id"]
    
    group = db.group_id_one(group_tg_id)
    if group is not None:
        business_detail_type = int(group["business_detail_type"])
        
        types = [100,
            101,
            102,
            103,
            200,
            201,
            203,
            204,
            210,
            211,
            701,
            702,
            703,
            800,
            802,
            803,
            804,
            805,
            1012,
            1042,
            1058,
        ]
        
        if business_detail_type in types:
            bot_url = helpp.get_bot_url(group_tg_id, 2)
            response_text = net.getChatNew(bot_url, group_tg_id)
            
            if "ok" in response_text and response_text["ok"]:
                result = response_text["result"]
                
                if not result["permissions"]["can_send_messages"]:
                    # print("aaa %s" % group_tg_id)
                    
                    net.notice_admin({
                        "group_tg_id": group_tg_id,
                        "type": 40,
                        "remark": "",
                        "created_at": assist.get_current_time(),
                    })
                    
            
            
def main():
    while True:
        item = db_redis.editInspect()
        # print(item)
        
        if item is None:
            print(assist.get_current_time())
            time.sleep(10)
        else:
            group_tg_id = item["group_tg_id"]
            user_tg_id = item["user_tg_id"]
            msg_tg_id = item["msg_tg_id"]
            info = item["text"]
            created_at = item["created_at"]
            
            if "checkJz" in item:
                checkJz(item)
                continue
            
            title = ""
            if "title" in item:
                title = item["title"]
                
            is_admin = db.group_admin_one(group_tg_id, user_tg_id)
            if is_admin:
                # print("%s %s is admin" % (group_tg_id, user_tg_id))
                continue 
            
            db.msg_edit_save(group_tg_id, user_tg_id, msg_tg_id, info, created_at)
            
            msgs = db.msg_edit_get(group_tg_id)
            
            # print("%s %s" % (group_tg_id, len(msgs)))
            
            if len(msgs) > 5:
                url = ""
                group = db.group_id_one(group_tg_id)
                if group is not None and "url" in group:
                    url = group["url"]
                    
                if int(group["flag"] == 2):
                    text_show = "<a href='%s'>%s</a> 2分钟内编辑信息超过5次\n\n" % (url, title)
                    for msg in msgs:
                        text_show += msg["info"]
                        text_show += "\n"
                        
                    xuncha = db.xuncha_one(group_tg_id)
                    if xuncha is not None:
                        text_show += "\n"
                        text_show += "@%s" % xuncha["username"]
                        
                    # print(text_show)    
                    
                    net.sendMessageOne(bot_url, notice_group_tg_id, text_show)    
                
                
if __name__ == '__main__':
    print("handleEditInspect...")
    main()
 
 