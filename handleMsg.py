import threading
import time
import datetime
import re

import helpp
from helpp import getFile, getFileDownloadUrl, downloadFile, getFileExt
from assist import get_current_time, get_current_timestamp, extract_trx_addresses, time2timestamp
from lib import db_redis
from lib import db
from handle import check_msg_word, check_user, msg_other
from config import svip_group_tg_id


thread_num = 128


def save_check_photo(chatId, userId, msgTgId, fileId):
    fileInfo = getFile(chatId, fileId)
    if fileInfo is not None:
        filePath = fileInfo['file_path']
        fileUniqueId = fileInfo['file_unique_id']
        downloadUrl = getFileDownloadUrl(chatId, filePath)
        savePath = downloadFile(downloadUrl, True)
        
        # print("%s %s | %s" % (chatId, userId, savePath))

        db_redis.mediaCheck({'chat_id': chatId, 'msg_id': msgTgId, 'user_id': userId, 'file_id': fileId, 'path': savePath})
        
        val = {
            'group_tg_id': chatId,
            'user_tg_id': userId,
            'message_tg_id': msgTgId,
            'image_path': savePath,
            "created_at_timestamp": get_current_timestamp(),
        }
        db_redis.adult_pic_set(val)


class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.msg_get()
            if item is None:
                # print("%s sleep 1，%s" % (threadName, get_current_time()))
                time.sleep(6)
            else:
                try:
                    # print(item)
                    
                    group_tg_id = item["group_tg_id"]
                    user_tg_id = item["user_tg_id"]
                    msg_tg_id = item["msg_tg_id"]
                    info = item["text"]
                    created_at = item["created_at"]
                    
                    is_edit = False
                    edit_date = -1
                    if "is_edit" in item and "edit_date" in item:
                        is_edit = item["is_edit"]
                        edit_date = item["edit_date"]
                    
                    if is_edit:
                        item_temp = item
                        item_temp["created_at"] = edit_date
                        db_redis.editInspect(item_temp)
                    
                    if re.search(r'\+\d+', info) is not None or re.search(r'下发\d+', info) is not None:
                        item_temp1 = item
                        item_temp1["checkJz"] = 1
                        db_redis.editInspect(item_temp1)

                    db.log_msg48_save(group_tg_id, user_tg_id, msg_tg_id, created_at)
                    db.message_save(group_tg_id, user_tg_id, msg_tg_id, info, created_at, item)
                    
                    if len(info) > 20:
                        if info.find("t") >= 0 or info.find("T") >= 0:
                            address = extract_trx_addresses(info)
                            if len(address) > 0:
                                for address_temp in address:
                                    db.log_msg_address_new_save(group_tg_id, user_tg_id, msg_tg_id, address_temp, created_at)
                            
                            
                    flag = item["flag"]
                    
                    user = None
                    if "user" in item:
                        user = item["user"]
                        
                    ope_flag = helpp.can_ope(group_tg_id, user_tg_id, True)
                    if not ope_flag:
                        # print("%s %s can't ope" % (group_tg_id, user_tg_id))
                        continue
                    
                    if int(group_tg_id) == svip_group_tg_id:
                        if db.cheats_special_one(user_tg_id):
                            bot_url = helpp.get_bot_url(group_tg_id, 1)
                            
                            if user is None:
                                net.sendMessageOne(bot_url, "1890717643", "用户，TGID %s 在平台骗子库名单中，请及时查看处理  @hwtb333" % user_tg_id)
                            else:
                                net.sendMessageOne(bot_url, "1890717643", "用户 @%s ，TGID XXXX 在平台骗子库名单中，请及时查看处理  @hwtb333" % (user["username"], user_tg_id))
                            
                            return
                        
                    if int(flag) == 2 and is_edit:
                        if int(group_tg_id) == -1002266508342 or True:
                            if time2timestamp(edit_date) - time2timestamp(created_at) > 300:
                                print("%s %s %s, 5分钟后编辑信息，发送时间%s，编辑时间%s" % (group_tg_id, user_tg_id, msg_tg_id, created_at, edit_date))
                                
                                db_redis.tgData_set({
                                    "typee": "delete",
                                    "group_tg_id": group_tg_id,
                                    "user_tg_id": user_tg_id,
                                    "message_tg_id": msg_tg_id,
                                    "reason": "5分钟后编辑信息，发送时间%s，编辑时间%s" % (created_at, edit_date),
                                })
                            
                    flag_continue = check_user.index(group_tg_id, user_tg_id, user, True, msg_tg_id)
                    if flag_continue:
                        flag_continue = check_msg_word.index(group_tg_id, user_tg_id, msg_tg_id, info)
                    
                    if flag_continue:
                        hasChinese = 2
                        forward_from = 2
                        has_hide_link = 2   
                        
                        if "hasChinese" in item:
                            hasChinese = int(item["hasChinese"])
                        if user is not None:
                            if "hasChinese" in user:
                                hasChinese = int(user["hasChinese"])
                            
                        if "forward_from" in item:
                            forward_from = int(item["forward_from"])    
                        if "has_hide_link" in item:
                            has_hide_link = int(item["has_hide_link"])
                        
                        is_reply_forward = 2
                        if "is_reply_forward" in item:
                            is_reply_forward = int(item["is_reply_forward"])
                        
                        flag = item["flag"]
                        trade_type = item["trade_type"]
                        
                        flag_continue = msg_other.index(group_tg_id, user_tg_id, msg_tg_id, user, info, hasChinese, forward_from, has_hide_link, flag, trade_type, is_reply_forward)
                    
                        if flag_continue and flag == 2:
                            is_photo = 2
                            if "is_photo" in item:
                                is_photo = int(item["is_photo"])
                            file_id = ""
                            if "file_id" in item:
                                file_id = item["file_id"]
                                
                            if is_photo == 1 and len(file_id) > 0:
                                save_check_photo(group_tg_id, user_tg_id, msg_tg_id, file_id)
                                
                                
                except Exception as e:
                    print(item)
                    print(e)
                

def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleMsg...")
    main()
    
    