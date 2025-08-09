import threading
import time

import net
from assist import get_current_time
from config import threadNumMaps
from lib import db_redis, db

thread_num = threadNumMaps['approveTd']


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.approveTd_get()
            if item is None:
                print("%s sleep 6，%s" % (threadName, get_current_time()))
                time.sleep(6)
            else:
                group_tg_id = int(item["group_tg_id"])
                user_tg_id = int(item["user_tg_id"])

                bot_tg_id = None
                if 'bot_tg_id' in item:
                    bot_tg_id = int(item["bot_tg_id"])

                flag = False
                if group_tg_id in [-1002665751021, -1002870801553, -1002708576004, -1002854347686]:
                    # -1002665751021 新群老板群
                    # -1002870801553 新好旺VIP交流群
                    # -1002708576004 土豆VIP交流群

                    obj = db.user_group_new_one_by_groups([-1002515276461, -1001753191368, -1001911254367], user_tg_id)
                    if obj is not None:
                        flag = True
                # if group_tg_id == -1002665751021:
                #     # -1002665751021 新群老板群
                #
                #     obj = db.user_group_new_one(-1002515276461, user_tg_id)
                #     if obj is not None:
                #         flag = True
                # elif group_tg_id == -1002870801553:
                #     # -1002870801553 新好旺VIP交流群
                #
                #     obj = db.user_group_new_one(-1001753191368, user_tg_id)
                #     if obj is not None:
                #         flag = True
                # elif group_tg_id == -1002708576004:
                #     # -1002708576004 土豆VIP交流群
                #
                #     obj = db.user_group_new_one(-1001911254367, user_tg_id)
                #     if obj is not None:
                #         flag = True
                elif group_tg_id == -1001824105782:
                    # -1002708576004 土豆VIP交流群

                    obj = db.user_group_new_one(-1002518430276, user_tg_id)
                    if obj is not None:
                        flag = True

                elif group_tg_id == -1002851218997:
                    # -1002851218997 土豆SVIP交流群

                    obj = db.user_group_new_one(-1002269548227, user_tg_id)
                    if obj is not None:
                        flag = True

                elif group_tg_id == -1002725449555:
                    obj = db.user_group_new_one_by_groups(["-1002269548227", "-1002870801553", "-1001753191368", "-1001601629727"], user_tg_id)
                    if obj is not None:
                        flag = True
                    print("%s %s" % (user_tg_id, flag))

                if flag:
                    if bot_tg_id is not None:
                        if bot_tg_id == 7808038529:
                            bot_url = "https://api.telegram.org/bot7808038529:AAEpZOqbl0CjQcfGNldpmLhFTHVzs6wReTo/"
                        elif bot_tg_id == 7580158587:
                            bot_url = "https://api.telegram.org/bot7580158587:AAHz39u5Lpy-59Ljw219R3AtvoqM6U81MiI/"
                    else:
                        bot_url = "https://api.telegram.org/bot8107033334:AAE3Qetvz1L2K3zGuQAM3T_7cb8qsdkhwV8/"

                    flag, description = net.approveChatJoinRequestWrap(bot_url, group_tg_id, user_tg_id)

                    print("%s %s" % (group_tg_id, user_tg_id))


def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleApprove...")
    main()
