import threading
import time

import helpp
import net
from config import threadNumMaps
from handle import callback
from lib import db_redis

thread_num = threadNumMaps['callback']


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.callback_get()
            if item is None:
                # print("%s sleep 2，%s" % (threadName, get_current_time()))
                time.sleep(2)
            else:
                # if "group_id" not in item:
                #     continue
                
                # print("aaa")
                # print(item)
                
                callback_query_id = item["callback_query_id"]
                group_id = item["group_id"]
                group_tg_id = item["group_tg_id"]
                user_tg_id = item["user_tg_id"]
                btn_message_id = item["btn_message_id"]
                info = item["info"]
                args = item["args"]
                
                open_status = 1
                if "open_status" in item:
                    open_status = int(item["open_status"])
                flag = 2
                if "flag" in item:
                    flag = int(item["flag"])
                    
                if flag == 2 and open_status != 1:
                    bot_url = helpp.get_bot_url(group_tg_id, 2)
                    
                    return net.sendAlert(bot_url, group_tg_id, user_tg_id, callback_query_id, "群内当前为下课状态，请耐心等待群老板上课后正常发言。")
                
                ope_flag = helpp.can_ope(group_tg_id, user_tg_id, True)
                if ope_flag:
                    callback.index(callback_query_id, group_id, group_tg_id, user_tg_id, btn_message_id, info, args)
                

def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleCallback...")
    main()
    
    