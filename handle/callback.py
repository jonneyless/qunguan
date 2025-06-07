import threading

import assist
import helpp
import net
from lib import db
from lib import db_redis
import config


def index(callback_query_id, group_id, group_tg_id, user_tg_id, btn_message_id, info, args):
    bot_url = helpp.get_bot_url(group_tg_id, 2)
    
    if info == "iHaveFollow" or info == "jiechujinyan":
        db_redis.s_callbackNum_set(user_tg_id)
        
        restrict_by_user = db.log_restrict_user_by_user_one(user_tg_id)
        if restrict_by_user:
            net.sendAlert(bot_url, group_tg_id, user_tg_id, callback_query_id, "人工禁言请联系群内交易员解封")
            
            return
    
    if info == "jiechujinyan":
        obj = db.user_group_new_one_all(group_tg_id, user_tg_id)
        if obj is not None and int(obj["status_restrict"]) == 1:
            net.sendAlert(bot_url, group_tg_id, user_tg_id, callback_query_id, "您没有被禁言")
            return
        
        if helpp.followGongqiu(user_tg_id):
            # print("jiechujinyan %s %s followHwgq, cancelRestrict" % (group_tg_id, user_tg_id))
            
            db_redis.tgData_set({
                "typee": "cancelRestrict",
                "group_tg_id": group_tg_id,
                "user_tg_id": user_tg_id,
                "reason": "jiechujinyan",
                "until_date": -1,
            })
            
            net.sendAlert(bot_url, group_tg_id, user_tg_id, callback_query_id, "解封成功")
        else:
            # print("jiechujinyan %s %s no followHwgq" % (group_tg_id, user_tg_id))
            
            tip = "你还没有关注@hwtb2"
            
            net.sendAlert(bot_url, group_tg_id, user_tg_id, callback_query_id, tip)
        
        