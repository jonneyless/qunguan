import json
import time

import helpp
import net
from lib import db_redis, db

def index(group_tg_id, user_tg_id, msg_tg_id, text, business_type, flag):
    if int(flag) == 2 and int(business_type) == 10:
        user_lock_rtn = db_redis.check_user_status(user_tg_id)
        
        if not user_lock_rtn:
            reply_data = db.reply_text_get()
            if reply_data is not None:
                reply_data_key = reply_data["keyy"]
                reply_data_val = reply_data["val"]
                
                reply_data_key = reply_data_key.split(",")
                
                for item in reply_data_key:
                    if len(item) > 0:
                        if text.find(item) >= 0:
                            
                            botUrl = helpp.get_bot_url(group_tg_id, 2)
                            
                            net.send_and_delete_last(botUrl, group_tg_id, reply_data_val, "si2025", msg_tg_id)
                            
                            db_redis.set_user_status(user_tg_id)
                                
                            break

