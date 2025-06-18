import threading
import time

from assist import get_current_time
from config import threadNumMaps
from lib import db
from lib import db_redis

thread_num = threadNumMaps['insert']

    
class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.db_msg_get()
            if item is None:
                print("%s sleep 10，%s" % (threadName, get_current_time()))
                time.sleep(10)
            else:
                sql = item["sql"]
                
                if sql.find("log_invite_link") >= 0:
                    if sql.find("群管备用机器人") >= 0 or sql.find("小助手") >= 0 or sql.find("公群助手") >= 0:
                        print("no log_invite_link")
                        continue
                
                # print(sql)
                
                # continue
                
                db.log_save(sql)
                
                # if sql.find("update") >= 0:
                #     pass
                # else:
                #     db.log_save(sql)
                
                # time.sleep(.1)


def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleInsert...")
    main()
    
    