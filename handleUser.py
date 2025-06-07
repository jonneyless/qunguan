import threading
import time

from assist import get_current_time
from lib import db
from lib import db_redis
import helpp
from config import official_bot_tg_ids
from handle import check_user, check_new_bot


thread_num = 8


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.user_get()
            if item is None:
                # print("%s sleep 3，%s" % (threadName, get_current_time()))
                time.sleep(3)
            else:
                group_tg_id = item["group_tg_id"]
                user_tg_id = item["user_tg_id"]
                
                # print("%s %s" % (group_tg_id, user_tg_id))
                
                if int(user_tg_id) in official_bot_tg_ids:
                    # print("hwdb %s" % user_tg_id)
                    continue
                
                if "invite_link" in item:
                    # 有链接肯定是进群，但是没有链接的有进群的，直接拉进群
                    invite_link = item["invite_link"]
                    
                    oper = None
                    if "oper" in item:
                        oper = item["oper"]
                        
                    db.log_invite_link_save(group_tg_id, user_tg_id, invite_link, oper)
                else:
                    # print("no invite_link %s" % item)
                    pass
                
                if "newer_is_bot" in item and "group_flag" in item and "oper" in item:
                    check_new_bot.index(int(item["group_flag"]), group_tg_id, user_tg_id, item["oper"])
                
                if "group_flag" in item and int(item["group_flag"]) == 4:
                    # print("game %s %s, %s %s %s" % (group_tg_id, item["group_flag"], item["username"], item["fullname"], user_tg_id))
                    db.user_save(user_tg_id, item["username"], item["fullname"], item["firstname"], item["lastname"])
                    continue
                
                if "in" in item:
                    ope_flag = helpp.can_ope(group_tg_id, user_tg_id, True)
                    if ope_flag:
                        flag_continue = check_user.index(group_tg_id, user_tg_id, item, False)
                        if flag_continue:
                            pass
                            # db_redis.user_in_set(item)
                            # 非骗子，非黑名单，昵称用户名正常的客服
                            # print("%s %s %s %s" % (group_tg_id, user_tg_id, item["username"], item["fullname"]))
                        
                    else:
                        # print("no ope %s %s" % (group_tg_id, user_tg_id))
                        pass
                
                db.user_save(user_tg_id, item["username"], item["fullname"], item["firstname"], item["lastname"])
                
                
def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleUser...")
    main()
    
    