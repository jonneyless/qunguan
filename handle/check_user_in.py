import threading

import assist
import helpp
from lib import db
from lib import db_redis
import template
import net
from config import vip_group_tg_id, svip_group_tg_id


def index(group_tg_id, user_tg_id):
    # 返回flag_restrict 是否禁言
    
    s_callbackNum = db_redis.s_callbackNum_get(user_tg_id)
    
    # print("s_callbackNum %s, %s" % (s_callbackNum, user_tg_id))
    
    if s_callbackNum > 5:
        return False
        
    # 群管理
    s_admin = db_redis.s_admin_get(user_tg_id)
    
    # print("s_admin %s, %s" % (s_admin, user_tg_id))
    
    if s_admin:
        return False
    else:
        s_admin_db = db.group_admin_single(user_tg_id)
        if s_admin_db:
            db_redis.s_admin_set(user_tg_id, 1)
            return False
        else:
            db_redis.s_admin_set(user_tg_id, 2)
    
    # svip群用户
    s_svip = db_redis.s_svip_get(user_tg_id)
    
    # print("s_svip %s, %s" % (s_svip, user_tg_id))
    
    if s_svip:
        return False
    else:
        s_svip_db = db.user_group_new_one(svip_group_tg_id, user_tg_id)
        if s_svip_db is not None:
            db_redis.s_svip_set(user_tg_id, 1)
            return False
        else:
            db_redis.s_svip_set(user_tg_id, 2)
            
    # vip群用户
    s_vip = db_redis.s_vip_get(user_tg_id)
    
    # print("s_vip %s, %s" % (s_vip, user_tg_id))
    
    if s_vip:
        return False
    else:
        s_vip_db = db.user_group_new_one(vip_group_tg_id, user_tg_id)
        if s_vip_db is not None:
            db_redis.s_vip_set(user_tg_id, 1)
            return False
        else:
            db_redis.s_vip_set(user_tg_id, 2)
            
    return True

