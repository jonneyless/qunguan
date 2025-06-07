import threading
import time
import datetime

import helpp
from assist import get_current_time
import assist
from lib import db_redis
from lib import dbLog as db
from helpp import getFileDownloadUrl, getFileExt, downloadFile, getFile
from lib.s3_helper import upload_files


thread_num = 32

    
class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.db_log_get()
            if item is None:
                # print("%s sleep 60，%s" % (threadName, get_current_time()))
                time.sleep(60)
            else:
                sql = item["sql"]
                
                # print(sql)
                # if sql.find("jia") >= 0:
                    # print(sql)
                
                if sql.find("update msg set flag") >= 0:
                    # continue
                    pass
                
                if sql.find("log_invite_link") >= 0:
                    if sql.find("群管备用机器人") >= 0 or sql.find("小助手") >= 0 or sql.find("公群助手") >= 0:
                        print("no log_invite_link")
                        continue
                    
                data_id = db.log_save(sql)
                
                # continue
                
                if "isPhoto" in item and int(item["isPhoto"]) == 1 or "isVideo" in item and int(item["isVideo"]) == 1 and False:
                    msg_id = data_id
                    
                    fileId = item["fileId"]
                    chatId = item["chat_id"]
                    message_tg_id = item["message_tg_id"]
                    
                    fileType = 'photo'
                    if int(item["isVideo"]) == 1:
                        fileType = 'video'
 
                    fileInfo = getFile(chatId, fileId)
                    if fileInfo is not None:
                        filePath = fileInfo['file_path']
                        fileUniqueId = fileInfo['file_unique_id']
                        downloadUrl = getFileDownloadUrl(chatId, filePath)
                        savePath = downloadFile(downloadUrl)
                        currentDateTime = datetime.datetime.now()
                        s3Path = "photos/%s/%s/%s.%s" % (currentDateTime.year, currentDateTime.month, fileUniqueId, getFileExt(savePath))
                        
                        upload_files(savePath, s3Path)
                        
                        print(s3Path)

                        db.message_update_media(msg_id, fileType, s3Path, item["mediaParams"], chatId, message_tg_id)
                    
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
    print("handleSql...")
    main()
    
    