import threading
import time

from assist import get_current_time, timestamp2time
from lib import db
from lib import db_redis
import helpp
import assist
import net
from handle import check_user, check_user_in
from config import vip_group_tg_id, svip_group_tg_id, boss_group_tg_id, ad_group_tg_id


lock = threading.Lock()


thread_num = 32


def get_text(title, welcome_info):
    if welcome_info is None:
        welcome_info = ""
    
    text = "欢迎来到【%s】\n" % title
    
    # text += "交易前请务必仔细阅读以下内容：\n"
    
    text += welcome_info
    text += "\n"
    text += "进群后请先仔细阅读交易流程，按正确的流程进行交易。\n"
    text += "任何私聊或在私群内对接的交易，产生的后果自行承担"

    return text


def get_text_new(title, welcome_info, welcome_info_append, business_detail_type, is_yinliu):
    #  << 帝江>>
    title = title.replace("<", "")
    title = title.replace(">", "")
    
    text = "欢迎来到【%s】\n" % title
    
    # text += "交易前请务必仔细阅读以下内容：\n"
    
    if welcome_info is None:
        welcome_info = ""
    
    text += welcome_info
    text += "\n"
    
    temp = helpp.get_welcome_info(welcome_info_append, business_detail_type, is_yinliu)
    
    text += temp
    
    text = text.replace("私聊交易或私群交易，纠纷一律不处理。", "<b>私聊交易或私群交易，纠纷一律不处理。</b>")
    text = text.replace("交易必须拉专群，公群内所有交易纠纷一律不处理。", "<b>交易必须拉专群，公群内所有交易纠纷一律不处理。</b>")
    text = text.replace("不报备、私聊或私群交易，纠纷一律不处理。", "<b>不报备、私聊或私群交易，纠纷一律不处理。</b>")
    
    # print("aaaaa\n")
    # print("%s \n %s\n" % (title, temp))
    # print("aaaaa\n")
    
    # text += "进群后请先仔细阅读交易流程，按正确的流程进行交易。\n"
    # text += "任何私聊或在私群内对接的交易，产生的后果自行承担"

    return text
    
    
def get_btns(group_tg_id, flag=False):
    jiaoyi = db.jiaoyi_one(group_tg_id)
    
    url = "https://t.me/hwtb673bot"
    if jiaoyi is not None:
        url = "https://t.me/%s" % jiaoyi["username"]
    
    btns_temp = [
        [
            {
                "text": "纠纷/违规举报",
                "url": "https://t.me/tudoukefu_1bot",
            },
        ],
        [
            {
                "text": "交易流程",
                "url": "https://t.me/TDDBliucheng",
            },
            {
                "text": "解除禁言",
                "callback_data": "jiechujinyan",
            },
        ],
        [
            {
                "text": "供求信息",
                "url": "https://t.me/hwdb3399",
            },
            {
                "text": "土豆公群",
                "url": "https://t.me/daqun30/153680",
            },
        ],
    ]
    
    btn = {
        "inline_keyboard": btns_temp
    }
    
    return btn
    

class MyThread(threading.Thread):
    def __init__(self, threadName):
        super(MyThread, self).__init__()
        self.threadName = threadName

    def run(self):
        threadName = self.threadName

        while True:
            item = db_redis.user_special_get()
            if item is None:
                # print("%s sleep 2，%s" % (threadName, get_current_time()))
                time.sleep(2)
            else:
                group_tg_id = item["group_tg_id"]
                user = item["from"]
                is_new = int(item["is_new"])
                
                title = ""
                if "title" in item:
                    title = item["title"]
                welcome_info = ""
                if "welcome_info" in item:
                    welcome_info = item["welcome_info"]
                
                
                welcome_info_append = ""
                if "welcome_info_append" in item:
                    welcome_info_append = item["welcome_info_append"]
                    
                is_yinliu = 2
                if "is_yinliu" in item and item["is_yinliu"] is not None:
                    is_yinliu = int(item["is_yinliu"])
                    
                business_detail_type = -1
                if "business_detail_type" in item:
                    business_detail_type = item["business_detail_type"]
                    
                
                user_tg_id = user["tg_id"]
                username = user["username"]
                fullname = user["fullname"]
                
                ope_flag = helpp.can_ope(group_tg_id, user_tg_id, True)
                
                if ope_flag:
                    if is_new == 1:
                        flag_continue = check_user.index(group_tg_id, user_tg_id, item, False)
                        if not flag_continue:
                            continue
                        
                        flag_restrict = check_user_in.index(group_tg_id, user_tg_id)
                        is_day15_user = False
                        user_in_group_first_time = -1
                        if flag_restrict:
                            current_timestamp = assist.get_current_timestamp()
                            user_in_group_first_time = helpp.get_user_in_group_first_time(user_tg_id)
                            
                            if user_in_group_first_time < current_timestamp - 86400 * 15:
                                flag_restrict = False
                                is_day15_user = True
                        
                        # 点了5次以上按钮，群老板，vip和svip
                        # 就不处理了
                        
                        # 关注gongqiu就不禁言了
                        # 特殊请求: 如果不是老用户，关注了也没用
                        
                        
                        flag = helpp.followGongqiu(user_tg_id)
                        
                        if flag:
                            if flag_restrict:
                                if not is_day15_user:
                                    # 新用户
                                    flag_restrict = True
                                else:
                                    # 老用户
                                    pass
                        else:
                            # 没有关注gongqiu，按照flag_restrict处理
                            pass
                        
                        if flag_restrict:
                            db_redis.tgData_set({
                                "typee": "restrict",
                                "group_tg_id": group_tg_id,
                                "user_tg_id": user_tg_id,
                                "reason": "进群禁言",
                                "until_date": -1,
                            })
                            
                            # print("restrict %s %s" % (group_tg_id, user_tg_id))
                        
                        # print("followGongqiu %s, is_day15_user %s, user_in_group_first_time %s, restrict %s, %s" % (flag, is_day15_user, timestamp2time(user_in_group_first_time), flag_restrict, user_tg_id))

                        # print("%s %s %s, sendSpecialWelcome %s" % group_tg_id, user_tg_id, flag_restrict, db_redis.special_welcome_get(group_tg_id))
                        
                        # vip_group_tg_id, svip_group_tg_id, boss_group_tg_id, ad_group_tg_id
                        
                        ids = [
                            vip_group_tg_id, svip_group_tg_id, boss_group_tg_id, ad_group_tg_id,
                            -1002674684024
                        ]
                        
                        if int(group_tg_id) == svip_group_tg_id or int(group_tg_id) in ids:
                            continue
                        
                        if int(business_detail_type) == 1000:
                            continue
                        
                        with lock:
                            if not db_redis.special_welcome_get(group_tg_id):
                                print("aaaaaa_send %s %s" % (group_tg_id, title))
                                
                                db_redis.special_welcome_set(group_tg_id)
                                db_redis.tgData_set({
                                    "typee": "sendSpecialWelcome",
                                    "group_tg_id": group_tg_id,
                                    "user_tg_id": user_tg_id,
                                    # "text": get_text(title, welcome_info),
                                    
                                    "text": get_text_new(title, welcome_info, welcome_info_append, business_detail_type, is_yinliu),
                                    
                                    "btns": get_btns(group_tg_id, flag)
                                })
                            
                            
def main():
    threads = []
    for i in range(thread_num):
        threads.append(MyThread("thread %s" % i))

    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == '__main__':
    print("handleUserSpecial...")
    main()
    
    