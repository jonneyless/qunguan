import threading
import time

from config import threadNumMaps
from lib import db_redis
import net
from assist import get_current_time, get_current_timestamp

thread_num = threadNumMaps['delMsg']


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            data = db_redis.msg_delete_get()
            if data is None:
                print("%s sleep 1，%s" % (threadName, get_current_time()))
                time.sleep(1)
            else:
                bot_url = data["bot_url"]
                group_tg_id = data["group_tg_id"]
                message_id = data["message_id"]
                send_timestamp = data["send_timestamp"]
                now_timestamp = get_current_timestamp()
                
                if now_timestamp - send_timestamp >= 15:
                    # print("del %s %s" % (group_tg_id, message_id))
                    net.deleteMessageOne(bot_url, group_tg_id, message_id)
                else:
                    # print("wait %s %s | %s" % (group_tg_id, message_id, (now_timestamp - send_timestamp)))
                    db_redis.msg_delete_set(data)
                    
                    
def main():
    print("thread_num %s" % thread_num)
    print("------------------------------")
    
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print("over...")


if __name__ == '__main__':
    main()
    
    