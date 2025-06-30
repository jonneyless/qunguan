import threading
import time
import math

from lib import db_redis
from lib import db
import net
import helpp
import assist

thread_num = 4
notice_group_tg_id_shangxiake = "-1001921374820"
notice_group_tg_id_laren = "-1002044510020"
notice_group_tg_id_pin_guize = "-1002203426095"


class MyThread(threading.Thread):
    def __init__(self, threadName, groups):
        super(MyThread, self).__init__()
        self.threadName = threadName
        self.groups = groups


    def run(self):
        threadName = self.threadName
        groups = self.groups
        
        groups_len = len(groups)
        kkk = 0
        for group in groups:
            kkk = kkk + 1
            print("%s %s/%s" % (threadName, kkk, groups_len))
            
            data_id = group["id"]
            flag = int(group["flag"])
            group_tg_id = group["chat_id"]
            title = group["title"]
            description = group["description"]
            
            num = 0
            if group["num"] is not None:
                num = int(group["num"])
                
            open_status = int(group["open_status"])
            has_hidden_members = int(group["has_hidden_members"])
            
            if title is None:
                title = ""
            if description is None:
                description = ""
            
            title_new = ""
            description_new = ""
            has_visible_history = -1
            can_send_messages = -1
            has_hidden_members_new = -1
            can_invite_users = -1
            invite_link = ""
            
            bot_url = helpp.get_bot_url(group_tg_id, 1)
            
            result = net.getChat(bot_url, group_tg_id)
            if result is not None:
                if "title" in result:
                    title_new = result["title"]
                
                if "description" in result:
                    description_new = result["description"]
                    
                if "invite_link" in result:
                    invite_link = result["invite_link"]

                if "has_visible_history" in result:
                    # 有 has_visible_history 并且 has_visible_history 为true, 为显示历史消息
                    # has_visible_history true
                    if result["has_visible_history"]:
                        has_visible_history = 1
                    else:
                        has_visible_history = 2
                        
                
                if has_visible_history != 1 and flag == 2:
                    text_show4 = title
                    text_show4 += "\n"
                    text_show4 += invite_link
                    text_show4 += "\n"
                    text_show4 += "历史不可见"
                    
                    print(text_show4)
                    
                    # net.notice_admin({
                    #     "group_tg_id": group_tg_id,
                    #     "type": 8,
                    #     "remark": text_show4,
                    #     "created_at": assist.get_current_time(),
                    # })
                    
                    net.sendCompanyNoticeNew(text_show4, notice_group_tg_id_pin_guize)
                
                
                                    
                                    
def main(groups):
    groups_len = len(groups)
    single_len = math.ceil(groups_len / thread_num)
    
    arr = []
    arr_temp = []
    
    for group in groups:
        if len(arr_temp) < single_len:
            arr_temp.append(group)
        else:
            arr.append(arr_temp)

            arr_temp = []
            arr_temp.append(group)
            
    if len(arr_temp) > 0:
        arr.append(arr_temp)

    arr_len = len(arr)
    
    print("thread_num %s" % arr_len)
    print("------------------------------")
    
    threads = []
    for i in range(arr_len):
        threads.append(MyThread("thread %s" % i, arr[i]))

    for t in threads:
        t.start()
    for t in threads:
        t.join()
    

if __name__ == '__main__':
    start = assist.get_current_timestamp()
    
    groups = helpp.get_groups_all()
    # groups = db.get_groups_all_test()
    
    main(groups)
    
    end = assist.get_current_timestamp()
    
    print("spend %s" % (end - start))
    
    