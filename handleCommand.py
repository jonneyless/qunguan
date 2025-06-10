import threading
import time

import helpp
from assist import get_current_time
from lib import db_redis
from handle import command, danbao, at


thread_num = 8


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.command_get()
            if item is None:
                # print("%s sleep 1，%s" % (threadName, get_current_time()))
                time.sleep(1)
            else:
                # print(item)

                if item["group_tg_id"] == -1002429135308:
                    print("%s %s %s" % (item["group_tg_id"], item["user_tg_id"], item["text"]))
                
                if item["text"] == "担保开启":
                    pass
                    # danbao.index(item["group_tg_id"], item["user_tg_id"], item["msg_tg_id"], item["text"], item["group"], item["created_at_timestamp"])
                else:
                    fullname = ""
                    if "fullname" in item:
                        fullname = item["fullname"]
                    is_at = -1
                    if "is_at" in item:
                        is_at = int(item["is_at"])
                    
                    if is_at < 0:
                        # print("%s %s %s" % (item["group_tg_id"], item["user_tg_id"], item["text"]))
                        
                        command.index(item["group_tg_id"], item["user_tg_id"], item["msg_tg_id"], item["text"], item["group"], 
                            item["reply_message_tg_id"], item["reply_user_tg_id"], item["reply_text"],
                            item["entity_usernames"], item["entity_user_tg_ids"],
                            item["created_at_timestamp"], fullname
                        )
                    else:
                        if len(item["entity_usernames"]) > 0:
                            if int(item["group_tg_id"]) == -1001846199438 or True:
                                # print("%s @ num %s" % (item["group_tg_id"], len(item["entity_usernames"])))
                                
                                at.index(item["group"]["title"], item["group_tg_id"], item["msg_tg_id"], item["user_tg_id"], item["text"], item["entity_usernames"], item["created_at_timestamp"])
                            
                            
def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleCommand...")
    main()
    
    