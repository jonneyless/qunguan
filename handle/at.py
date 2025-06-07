import json
import time

import helpp
import net
from lib import db_redis, db
from assist import get_hour_int


def index(title, group_tg_id, msg_tg_id, user_tg_id, text, entity_usernames, created_at_timestamp):
    hour = get_hour_int()
    
    if hour >= 1 and hour < 9:
        has_official = False
        
        for entity_username in entity_usernames:
            username = entity_username
            
            obj = db.official_one_by_username(username)
            if obj is None:
                obj = db.official_username_one(username)
        
            if obj is not None:
                db_redis.qunguan_at_official_set({
                    "title": title,
                    "group_tg_id": group_tg_id,
                    "username": username,
                    "text": text,
                    "user_tg_id": user_tg_id,
                })
                break
    else:
        official_num = 0
        usernames = entity_usernames
    
        for username in usernames:
            obj = db.official_one_by_username(username)
            if obj is None:
                obj = db.official_username_one(username)
            
            if obj is not None:
                official_num = official_num + 1

        if official_num > 0:
            helpp.user_at_official_set(group_tg_id, user_tg_id, created_at_timestamp)

        at_official_num = helpp.user_at_official_get_num(group_tg_id, user_tg_id, created_at_timestamp)
        if at_official_num > 3:
            # print("%s %s redis_at_official_num %s" % (group_tg_id, user_tg_id, at_official_num))
            
            botUrl = helpp.get_bot_url(group_tg_id, 2)
            
            net.send_and_delete_last(botUrl, group_tg_id, "小二正在火速赶来，请客官稍安勿躁，不要短时间连续@。", "many_official_time2025", msg_tg_id)
            
        if official_num >= 2:
            botUrl = helpp.get_bot_url(group_tg_id, 2)
            
            net.send_and_delete_last(botUrl, group_tg_id, "请只@一位负责处理该事务的工作人员，不要同时@多个工作人员，以免多个工作人员都前来围观，造成资源浪费。", "many_official20205", msg_tg_id)

            