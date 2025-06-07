from lib import db
from lib import db_redis
import assist 
import helpp


# ==========================================================================================================================================

def init():
    start = assist.get_current_timestamp()
    
    # cheats = db.cheats_all()
    # cheats_len = len(cheats)
    # print("cheats len %s" % cheats_len)
    # num = 0
    # for item in cheats:
    #     num = num + 1
    #     user_tg_id = item["tgid"]
    #     if assist.is_number(user_tg_id):
    #         db_redis.cheat_one_set(user_tg_id)
    
    cheat_tgids = helpp.get_cheat_tgids_all()
    cheats_len = len(cheat_tgids)
    print("cheats len %s" % cheats_len)
    num = 0
    for cheat_tgid in cheat_tgids:
        num = num + 1
        user_tg_id = cheat_tgid
        if assist.is_number(user_tg_id):
            db_redis.cheat_one_set(user_tg_id, False)
        
        if num % 1000 == 0:
            print("cheats %s/%s, %s" % (num, cheats_len, user_tg_id))
        
        
    # ===分割线===
    
    
    cheats_special = db.cheats_special_all()
    cheats_special_len = len(cheats_special)
    print("cheats_special len %s" % cheats_special_len)
    num = 0
    for item in cheats_special:
        num = num + 1
        user_tg_id = item["tgid"]
        if assist.is_number(user_tg_id):
            db_redis.cheat_special_one_set(user_tg_id)
    
    end = assist.get_current_timestamp()
    
    print("spend %s" % (end - start))
        
        
if __name__ == '__main__':
    print("init...")
    init()
