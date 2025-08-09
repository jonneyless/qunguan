import os
import time
import threading
import filetype
import requests

import assist
import helpp
import net
from lib import db_redis, db


thread_num = 4


def ocr(path):
    mime = "image/jpeg"
    kind = filetype.guess(path)
    if kind is not None:
        mime = kind.mime

    r = requests.post('http://62.72.46.166:8501/ocr', files={'image': (path, open(path, 'rb'), mime)})

    return r.json()['results']


def index(threadName):
    while True:
        data = db_redis.mediaCheck()
        if data is None:
            print("%s, sleep 3s %s" % (threadName, assist.get_current_time()))
            time.sleep(3)
        else:
            chatId = int(data['chat_id'])
            msgId = data['msg_id']
            userId = data['user_id']
            fileId = data['file_id']
            path = data['path']
            
            # print("%s, redis len %s" % (threadName, db_redis.data_len("qunguan_:check:media:2025")))
            # print(path)
            
            # continue
            
            if not os.path.exists(path):
                # print("%s not exist" % path)
                continue
            else:
                pass
            
            time_start = assist.get_current_timestamp()
            out = ocr(path)
            time_end = assist.get_current_timestamp()
            time_spend = int(time_end - time_start)
            
            # os.remove(path)
    
            text = ""
            for line in out:
                if 'text' not in line:
                    continue
    
                if line['text'] == '':
                    continue
    
                text += line['text'] + "\n"
            
            text_temp = text
            text_temp = text_temp.replace("\n", "")
            text_temp = text_temp.replace(" ", "")
            
            text_show = "path: %s\n" % path
            text_show += "text: %s\n" % text_temp[0:20]
            text_show += "spend: %s\n" % time_spend
            text_show += "%s %s" % (chatId, userId)
            
            # print(text_show)
            
            if len(text) == 0:
                continue

            if '好旺' in text or '汇旺' in text:
                bot_url = "https://api.telegram.org/bot7650235310:AAGyIgtvoParADrNwG3nZU8lv8Fprp5LpUU/"
                group = db.group_id_one(chatId)
                text = "%s\n%s" % (group['title'], group['url'])
                trader = db.jiaoyi_one(chatId)
                if trader is not None:
                    text += "\n\n@%s" % trader['username']

                net.sendPhoto(bot_url, -1002697742605, path, text)
            
            result = helpp.has_p_restrict_word(text)
            if result is not None:
                name = result["name"]
                level = int(result["level"])
                
                reason = "上传图片中包含违禁词：%s" % (name)
                reason_temp = "===>%s %s %s, path %s" % (chatId, userId, reason, path)
    
                # if chatId != -1001846199438:
                #     # return
                #     continue
    
                # print(reason_temp)
    
                if level == 1:
                    db_redis.tgData_set({
                        "typee": "delete",
                        "group_tg_id": chatId,
                        "user_tg_id": userId,
                        "message_tg_id": msgId,
                        "reason": reason,
                    })
                elif level == 4:
                    db.cheat_save(userId, reason)
    
                    db_redis.tgData_set({
                        "typee": "deleteAll",
                        "group_tg_id": chatId,
                        "user_tg_id": userId,
                        "message_tg_id": msgId,
                        "reason": reason,
                    })
                    db_redis.tgData_set({
                        "typee": "restrict",
                        "group_tg_id": chatId,
                        "user_tg_id": userId,
                        "reason": reason,
                    })
                elif level == 2:
                    db_redis.tgData_set({
                        "typee": "deleteAll",
                        "group_tg_id": chatId,
                        "user_tg_id": userId,
                        "message_tg_id": msgId,
                        "reason": reason,
                    })
                    db_redis.tgData_set({
                        "typee": "restrict",
                        "group_tg_id": chatId,
                        "user_tg_id": userId,
                        "reason": reason,
                    })


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName
        
        index(threadName)
        
        
def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()
        
        
if __name__ == '__main__':
    print("checkMedia...")
    main()
        
        