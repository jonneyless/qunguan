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
notice_group_tg_id_pin_guize = "-1002317033298"
notice_group_tg_id_permission = "-1002320993151"


def check_permission(groupId, result):
    if "title" in result and "permissions" in result:
        groupTitle = result['title']
        permissions = result['permissions']
        
        for name in permissions:
            print("%s %s" % (name, permissions[name]))
        
        cacheData = db_redis.group_permission_get(groupId)
        
        if cacheData is not None:
            for permission in permissions:
                if cacheData[permission] is None or cacheData[permission] != permissions[permission]:
                    status = "关闭"
                    if permissions[permission]:
                        status = "打开"
                        
                    text_show = "群组：%s\n权限 %s 变更：%s" % (groupTitle, permission, status)

                    net.sendCompanyNotice(text_show, notice_group_tg_id_permission)
                    
        db_redis.group_permission_set(groupId, permissions)


def update_username(data_id, group, result):
    username_old = ""
    if "username" in group:
        username_old = group["username"]
    
    if result is not None and "username" in result:
        username = result["username"]
        
        if username_old != username:
            db.group_update_username(data_id, username)
            
        if "active_usernames" in result and len(result["active_usernames"]) > 1:
            net.sendCompanyNotice("@%s 存在多用户名，注意核对，@xin698" % username, notice_group_tg_id_permission)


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
            
            num_new = net.getChatMembersCount(bot_url, group_tg_id)
            result = net.getChat(bot_url, group_tg_id)
            
            update_username(data_id, group, result)
            
            if result is not None:
                check_permission(group_tg_id, result)
                
                if "title" in result:
                    title_new = result["title"]
                    
                if "unrestrict_boost_count" in result:
                    net.sendYunwei("%s %s, 开启了助力" % (group_tg_id, title_new), "-1002160189822")
                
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
                
                if "has_hidden_members" in result:
                    if result["has_hidden_members"]:
                        has_hidden_members_new = 1
                    else:
                        has_hidden_members_new = 2
                        
                if num_new > 100 and int(group["yajin_all"]) > 0 and has_hidden_members_new == 2:
                    jiaoyi = db.jiaoyi_one(group_tg_id)
                    if jiaoyi is not None:
                        text_show5 = "%s 没有开启隐藏群成员" % group["title"]
                        
                        net.sendGongqunZhuli(text_show5, jiaoyi["user_id"])
                        
                if "permissions" in result:
                    permissions = result["permissions"]
                    if "can_send_messages" in permissions:
                        if permissions["can_send_messages"]:
                            can_send_messages = 1
                        else:
                            can_send_messages = 2
                    if "can_invite_users" in permissions:
                        if permissions["can_invite_users"]:
                            can_invite_users = 1
                        else:
                            can_invite_users = 2
            
                if title != title_new:
                    print("%s title：| %s | %s" % (group_tg_id, title, title_new))
                    db.group_update_title(data_id, title_new)
                
                if description != description_new:
                    print("%s description：| %s | %s" % (group_tg_id, description, description_new))
                    db.group_update_description(data_id, description_new)
                    
                if num != num_new:
                    print("%s num：| %s | %s" % (group_tg_id, num, num_new))
                    db.group_update_num(data_id, num_new)
                    
                if has_hidden_members != has_hidden_members_new:
                    print("%s has_hidden_members：| %s | %s" % (group_tg_id, has_hidden_members, has_hidden_members_new))
                    db.group_update_has_hidden_members(data_id, has_hidden_members_new)
                
                if can_send_messages > 0:
                    open_status_text = "上课中"
                    if open_status == 2:
                        open_status_text = "下课中"
                    
                    can_send_messages_text = "正常"
                    if can_send_messages == 2:
                        open_status_text = "禁言中"
                    
                    if open_status != can_send_messages:
                        text_show = "%s 开群状态异常\n" % title_new
                        text_show += "上课状态：%s\n" % open_status_text
                        text_show += "群状态：%s\n" % can_send_messages_text
                        
                        net.notice_admin({
                            "group_tg_id": group_tg_id,
                            "type": 22,
                            "remark": text_show,
                            "created_at": assist.get_current_time(),
                        })
                        
                        if flag == 2:
                            admin_xuncha = db.admin_xuncha_one(group_tg_id)
                            if admin_xuncha is not None:
                                text_show += "\n@%s" % admin_xuncha["username"]
                        else:
                            text_show += "\n@hwdb984"
                        
                        net.sendCompanyNotice(text_show, notice_group_tg_id_shangxiake)
                
                if can_invite_users == 1:
                    text_show1 = "%s 打开了邀请人权限" % title_new
                    
                    net.notice_admin({
                        "group_tg_id": group_tg_id,
                        "type": 21,
                        "remark": text_show1,
                        "created_at": assist.get_current_time(),
                    })
                    
                    net.sendCompanyNotice(text_show1, notice_group_tg_id_laren)
                    
                if flag == 2:
                    if "pinned_message" in result:
                        pinned_message = result["pinned_message"]
                        
                        if "text" in pinned_message:
                            pinned_message_text = pinned_message["text"]
                            
                            if pinned_message_text.find("本公群规则") == -1:
                                text_show2 = title
                                text_show2 += "\n"
                                text_show2 += "最新置顶置顶信息中不包含：本公群规则"
                                
                                jiaoyi = db.jiaoyi_one(group_tg_id)
                                if jiaoyi is not None:
                                    text_show2 += "\n\n@%s" % jiaoyi["username"]
                                
                                net.sendCompanyNoticeNew(text_show2, notice_group_tg_id_pin_guize)
                    
                    if len(description_new) > 0:
                        usernames = assist.get_username_by_text(description_new)
                        
                        if len(usernames) > 0:
                            for username in usernames:
                                temp = db.admin_one_username(group_tg_id, username)
                                if temp is None:
                                    official_username = db.official_username_one(username)
                                    if official_username is None:
                                        text_show3 = title
                                        text_show3 += "\n"
                                        text_show3 += invite_link
                                        text_show3 += "\n"
                                        text_show3 += "群简介中出现非本群管理,：@%s" % username
                                        
                                        net.notice_admin({
                                            "group_tg_id": group_tg_id,
                                            "type": 8,
                                            "remark": text_show3,
                                            "created_at": assist.get_current_time(),
                                        })
                    
                    if has_visible_history != 1:
                        text_show4 = title
                        text_show4 += "\n"
                        text_show4 += invite_link
                        text_show4 += "\n"
                        text_show4 += "历史不可见"
                        
                        net.notice_admin({
                            "group_tg_id": group_tg_id,
                            "type": 9,
                            "remark": text_show4,
                            "created_at": assist.get_current_time(),
                        })
                        
                        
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
    net.sendCompanyNotice(assist.get_current_date(), notice_group_tg_id_permission)
    
    start = assist.get_current_timestamp()
    
    groups = helpp.get_groups_all()
    # groups = db.get_groups_all_test()

    main(groups)
    
    end = assist.get_current_timestamp()
    
    print("spend %s" % (end - start))
    
    