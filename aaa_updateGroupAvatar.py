import hashlib
import os
import threading
import time

from assist import get_current_time
from helpp import get_bot_url, downloadPhoto, updateChatPhoto
from lib import db_redis
from lib.db import check_group_photo_md5, get_group_photo, set_group_photo, update_group_photo, official_one
from net import getFile, sendMessageOne

thread_num = 1


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.updateAvatar()
            if item is None:
                print("%s sleep 2，%s" % (threadName, get_current_time()))
                time.sleep(2)
            else:
                chatId = item["group_id"]
                userId = item["user_id"]
                msgId = item["msg_id"]
                fileUrl = item["file_id"]
                
                if not official_one(userId):
                    print("error user %s" % userId)
                    continue
                
                
                fileData = fileUrl.split("_")
                # fileUrl = "http://image.com/static"
                # fileUrl = "http://image.huione.cloud/static"
                fileUrl = "http://image.fsa88.xyz/static"
                for datum in fileData:
                    fileUrl += "/" + datum
                fileUrl += '.jpg'

                # print(fileUrl)
                
                
                bot_url = get_bot_url(chatId, 1)

                # photoInfo = getFile(bot_url, fileId)
                # photoPath = downloadPhoto(bot_url, photoInfo['file_path'])
                
                photoPath = downloadPhoto(fileUrl)
                
                with open(photoPath, 'rb') as fp:
                    data = fp.read()
                fileMd5 = hashlib.md5(data).hexdigest()

                if check_group_photo_md5(fileMd5):
                    # print("该文件已使用，请更换, md5: %s" % fileMd5)
                    
                    sendMessageOne(bot_url, chatId, "该文件已使用，请更换，%s" % fileMd5, msgId)
                    continue

                if not updateChatPhoto(chatId, photoPath):
                    sendMessageOne(bot_url, chatId, "更新失败，请重试", msgId)
                    continue

                set_group_photo(chatId, fileUrl, fileMd5, photoPath)
                
                sendMessageOne(bot_url, chatId, "已完成群头像更新", msgId)
                    
                os.remove(photoPath)


def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleUpdateGroupAvatar...")
    main()
