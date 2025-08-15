import datetime
import re

import assist
import helpp
import net
import template
from config import check_words
from handle import danbao
from lib import db
from lib import db_redis


def showAdmins(bot_url, group_tg_id, srcGroupId):
    admins = db.group_admin_one_all(srcGroupId)
    officialTgIds = db.official_all_tgIds()

    boss = []
    salesman = []
    for admin in admins:
        if admin['user_id'] in officialTgIds:
            continue

        if admin['custom_title'] == '本公群老板，小心骗子假冒':
            boss.append('%s @%s' % (admin['user_id'], admin['username']))
            continue

        if admin['custom_title'] == '本公群业务员，小心骗子假冒':
            salesman.append('%s @%s' % (admin['user_id'], admin['username']))
            continue

    content = "本群管理\n"

    if len(boss) > 0:
        content += "\n群老板：\n%s" % ('\n'.join(boss))

    if len(salesman) > 0:
        content += "\n业务员：\n%s" % ('\n'.join(salesman))

    net.sendMessageOne(bot_url, group_tg_id, content)
    

def recycleAdmin(bot_url, group_tg_id):
    admins = db.get_group_not_official_admin(group_tg_id)
    admins_empty_num = 0
    admins_empty_num_ok = 0

    for admin_item in admins:
        admins_empty_num = admins_empty_num + 1

        # flag = net.remove_admin(bot_url, group_tg_id, admin_item["user_id"])
        flag = net.promote_empty_admin(bot_url, group_tg_id, admin_item["user_id"])
        if flag:
            admins_empty_num_ok = admins_empty_num_ok + 1

    return admins_empty_num != admins_empty_num_ok
    
    
def closeGroup(bot_url, group):
    group_tg_id = group['tg_id']
    flag = net.setChatPermissions(bot_url, group_tg_id, False)
    if flag:
        db.group_set_open_status(group, 2)
        net.sendMessageOne(bot_url, group_tg_id, template.msg_group_close(group['is_yinliu'] == 1))
    else:
        net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
        
        
def setGroupTitle(bot_url, group_tg_id, title_new, title_old, notice=False):
    flag = net.setChatTitle(bot_url, group_tg_id, title_new)
    if flag:
        if notice:
            net.sendMessageOne(bot_url, group_tg_id, "修改成功")

        db_redis.checkPinMessage_set({
            "type": "change_title",
            "chat_id": group_tg_id,
            "new_chat_title": title_new,
            "old_chat_title": title_old,
        })

        # print("sj change_title %s %s" % (group_tg_id, title_new))

        db_redis.sj_msg_set({
            "group_tg_id": group_tg_id,
            "created_at_timestamp": assist.get_current_timestamp(),
            "created_at": assist.get_current_time(),
            "title_new": title_new,
        })
    elif notice:
        net.sendMessageOne(bot_url, group_tg_id, "修改失败，请稍后重试")
        
        

def index(group_tg_id, user_tg_id, msg_tg_id, text, group, reply_message_tg_id, reply_user_tg_id, reply_text, entity_usernames, entity_user_tg_ids, created_at_timestamp, fullname):
    title = group["title"]
    group_flag = int(group["flag"])
    search_sort = group["search_sort"]
    
    reply_message_tg_id = int(reply_message_tg_id)
    
    
    if text == "验证" or text == "验群":
        official = db.official_one(user_tg_id)
        if official:
            # print("delete url %s %s" % (group_tg_id, user_tg_id))
            
            db_redis.bot_url_del(group_tg_id, 1)
            db_redis.bot_url_del(group_tg_id, 2)
            db_redis.bot_url_del(group_tg_id, 3)
            db_redis.bot_url_del(group_tg_id, 4)
    
    
    check_flag = False
    for check_word in check_words:
        if text.find(check_word) >= 0:
            check_flag = True
            break
    
    if int(group_tg_id) == -1002179128124:
        bot_url = helpp.get_bot_url(group_tg_id, 4, True)
        # print(bot_url)
    
    if check_flag:
        status_check_group = db_redis.status_check_group_get(group_tg_id)

        if status_check_group is None:
            bot_url = helpp.get_bot_url(group_tg_id, 4, True)
            
            is_qunguan = False
            # if db.group_admin_one(group_tg_id, config.qunguan_tg_id_new):
            #     bot_url = config.qunguan_bot_url_new
            #     is_qunguan = True
            # else:
            #     flag_admin, flag_in = net.getChatMemberAdmin(config.qunguan_bot_url_new, group_tg_id, config.qunguan_tg_id_new)
                
            #     print("yanzheng flag_admin %s flag_in %s" % (flag_admin, flag_in))
                
            #     if flag_admin or flag_in:
            #         bot_url = config.qunguan_bot_url_new
            #         is_qunguan = True
            #     if flag_admin:
            #         db.group_admin_save(group_tg_id, config.qunguan_tg_id_new, "")
                
            
            group_official_admins = db.db_get_group_official_admin_new(group_tg_id)
            group_official_admin_num = len(group_official_admins)
            
            m = None
            if group_official_admin_num >= 2:
                info = template.msg_notice_group_true(group_official_admins, "")
                if not is_qunguan:
                    info = "本群验群，请点击下方群管自助验群。"
                
                net.send_btn_and_delete_last(bot_url, group_tg_id, info, template.btn_kefu(), "check2025")
            else:
                info = template.msg_notice_group_false()
                if not is_qunguan:
                    info = "本群验群，请点击下方群管自助验群。"
                
                # net.sendMessageOne(bot_url, group_tg_id, info)
                net.send_btn_and_delete_last(bot_url, group_tg_id, info, template.btn_kefu(), "check2025")

            db_redis.status_check_group_set(group_tg_id)

        return
    

    # if text == "设置群头像":
    #     official = db.official_one(user_tg_id)
    #
    #     if official:
    #         bot_url = helpp.get_bot_url(group_tg_id, 1, True)
    #
    #         net.sendMessageOne(bot_url, group_tg_id, "请发送图片地址")
    #
    #         db_redis.waitingAvatar(group_tg_id, user_tg_id)
    #
    #     return


    if text == "删除群头像":
        official = db.official_one(user_tg_id)

        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)

            net.deleteChatPhoto(bot_url, group_tg_id)

        return


    if group_flag == 4:
        if text == "下管理":
            # 移除非官方 管理
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
                
                admins = db.get_group_not_official_admin(group_tg_id)
                admins_empty_num = 0
                admins_empty_num_ok = 0
                
                for admin_item in admins:
                    admins_empty_num = admins_empty_num + 1 
                    
                    flag = net.remove_admin(bot_url, group_tg_id, admin_item["user_id"])
                    if flag:
                        admins_empty_num_ok = admins_empty_num_ok + 1
                    
                info = "成功"
                if admins_empty_num != admins_empty_num_ok:
                    info = "部分管理操作失败，请重试"
                    
                m_id = net.sendMessageOne(bot_url, group_tg_id, info)
                
            return
        
        if text.startswith("下管理"):
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
    
                admin = None
                if reply_user_tg_id is not None and reply_user_tg_id > 0:
                    admin = db.group_admin_one(group_tg_id, reply_user_tg_id)
                else:
                    pattern = r'下管理\s*@([^\s]*)'
                    result = re.search(pattern, text)
                    if result is None:
                        return net.sendMessageOne(bot_url, group_tg_id, "命令格式错误")
                    else:
                        admin = db.get_group_admin_by_username(group_tg_id, result.group(1))
    
                if admin is None:
                    return net.sendMessageOne(bot_url, group_tg_id, "该管理不存在")
    
                flag = net.remove_admin(bot_url, group_tg_id, admin['user_id'])
                if flag:
                    net.sendMessageOne(bot_url, group_tg_id, "成功")
                else:
                    net.sendMessageOne(bot_url, group_tg_id, "请重试")
                
            return
                
        if text == "开启权限":
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
                
                flag = False
                
                # print("open %s %s %s" % (group_tg_id, user_tg_id, fullname))
                
                if fullname.find("交易") > 0:
                    flag = net.promote_admin(bot_url, group_tg_id, user_tg_id, False)
                else:
                    flag = net.promote_admin(bot_url, group_tg_id, user_tg_id, True)
                    
                if flag:
                    db.group_admin_save(group_tg_id, user_tg_id)
                    
                    message_id = net.sendMessageOne(bot_url, group_tg_id, "开启成功")
            return
    
        if int(reply_user_tg_id) > 0 and text.find("设置管理") == 0:
            custom_title = text.replace("设置管理", "")
                
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
                # bot_url, chat_id, user_id, title, short=True
                flag = net.game_promote_admin_title(bot_url, group_tg_id, reply_user_tg_id, custom_title, True)
                if flag:
                    db.group_admin_save(group_tg_id, reply_user_tg_id, custom_title)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
                else:
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
        
        
        if int(reply_user_tg_id) > 0 and text.find("设置媒体管理") == 0:
            custom_title = text.replace("设置媒体管理", "")
                
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
                # bot_url, chat_id, user_id, title, short=True
                flag = net.game_promote_admin_title(bot_url, group_tg_id, reply_user_tg_id, custom_title, False)
                if flag:
                    db.group_admin_save(group_tg_id, reply_user_tg_id, custom_title)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
                else:
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_error())

        # if text == "验群" or text == "验证":
        #     bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        #     if bot_url is None:
        #         return
            
        #     net.send_and_delete_last(bot_url, group_tg_id, template.msg_notice_game_group_true(), "gameYanzheng")
    
        return
    
    if text == "本群规则置顶":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            group_fullinfo = db.get_group_fullinfo(group_tg_id)
            
            if group_fullinfo is not None and group_fullinfo["rules"] is not None:
                m_id = net.send_and_delete_last(bot_url, group_tg_id, group_fullinfo["rules"], "groupRules")
                if m_id is not None:
                    net.pinChatMessage(bot_url, group_tg_id, m_id)
            
        return
    
    if text.startswith("转-"):
        official = db.official_one(user_tg_id)
        if official:
            destBotUrl = helpp.get_bot_url(group_tg_id, 1, True)
        
            srcGroupId = text.replace("转", "")
            srcGroup = db.get_group_fullinfo(srcGroupId)
            if srcGroup is None:
                return net.sendMessageOne(destBotUrl, group_tg_id, "ID为 %s 的群不存在，请重新输入！", msg_tg_id)
        
            destGroup = db.get_group_fullinfo(group_tg_id)
            destGroupNum = destGroup['group_num']
            pattern = r'公群(\d+)'
            result = re.search(pattern, destGroup['title'])
            if result is not None:
                destGroupNum = result.group(1)
        
            srcBotUrl = helpp.get_bot_url(srcGroupId, 1, True)
            chatInfo = net.getChatInfo(srcBotUrl, srcGroupId)
        
            # 同步群名
            title_new = chatInfo['title'].replace('【办理转押中】', '')
            title_new = title_new.replace("土豆公群", "公群")
            title_new = title_new.replace('公群%s' % srcGroup['group_num'], '公群%s' % destGroupNum)
            setGroupTitle(destBotUrl, group_tg_id, title_new, title)
        
            # 同步简介
            if 'description' in chatInfo:
                net.setChatDescription(destBotUrl, group_tg_id, chatInfo['description'])
        
            # 同步规则
            if 'rules' in srcGroup:
                net.unpinAllChatMessages(destBotUrl, group_tg_id)
                net.sendMessageOne(destBotUrl, group_tg_id, srcGroup['rules'], 0, True)
        
            # db.groupTransfer(group_tg_id, srcGroup)
            db.groupTransfer(group_tg_id, srcGroup, destGroupNum)
            showAdmins(destBotUrl, group_tg_id, srcGroupId)
            net.transferGroup(srcGroupId, group_tg_id)
            
            destGroup['title'] = title_new
            destGroup["group_num"] = destGroupNum
            
            db.group_trade_report_truncate(group_tg_id)
            
            try:
                db.copy_group_trade_data(srcGroupId, group_tg_id)
                # temp = 1 / 0
            except:
                net.sendMessageOne(destBotUrl, group_tg_id, "报备数据同步失败，请手动操作", msg_tg_id)
                # print("copy_group_trade_data error")
            
            log_danbao_old = danbao.index(srcGroupId, user_tg_id, -1, '担保关闭z%s' % group_tg_id, srcGroup, created_at_timestamp, None)
            log_danbao_new_id = danbao.index(group_tg_id, user_tg_id, -1, '担保开启', destGroup, created_at_timestamp, None)
            
            if log_danbao_old is not None and log_danbao_new_id is not None:
                db.danbao_update_transfer_data(log_danbao_old, log_danbao_new_id)

            net.deleteMessages(destBotUrl, group_tg_id, [msg_tg_id])
    
        return None
    
    if text == "公群转押":
        # 给非官方管理，空管理
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '本群办理转押中，如有纠纷或未完成交易的，请2小时内及时联系我申报！', pin=True)
            net.deleteMessages(bot_url, group_tg_id, [msg_tg_id])
            title_new = title.replace('已押', '【办理转押中】已押')
            title_new = title_new.replace("土豆公群", "公群")
            setGroupTitle(bot_url, group_tg_id, title_new, title)
            closeGroup(bot_url, group)
            
        return
    
    
    if text == "公群退押":
        # 给非官方管理，空管理
        official = db.official_one(user_tg_id)
        if official:
            group_boss = db.group_admin_title_one(group_tg_id, 1)

            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '本群办理退押中，如有纠纷或未完成交易的，请2小时内及时联系我申报，已办理退押过后不予受理！', pin=True)
            net.deleteMessages(bot_url, group_tg_id, [msg_tg_id])
            title_new = title.replace('已押', '【办理退押中】已押')
            title_new = title_new.replace("土豆公群", "公群")
            setGroupTitle(bot_url, group_tg_id, title_new, title)
            closeGroup(bot_url, group)
            recycleAdmin(bot_url, group_tg_id)

            if group_boss is not None:
                net.sendMessageOne(bot_url, group_tg_id, '@%s 请提供下押原地址' % group_boss['username'])
                
        return
    
    
    if text.startswith("公群押金下发"):
        # 给非官方管理，空管理
        official = db.official_one(user_tg_id)
        if official:
            pattern = r'公群押金下发\s*(\d+\.?\d?)\s*[uU]'
            result = re.search(pattern, text)
            if result is None:
                return None
    
            decreaseDeposit = helpp.to_num_new(result.group(1))
    
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '本群办理押金下发中，如有纠纷或未完成交易的，请2小时内及时联系我申报！', pin=True)
            net.deleteMessages(bot_url, group_tg_id, [msg_tg_id])
    
            pattern = r'公群(\s*)(\d+)(.*)已押(\s*)([\d\.]*)([百千万亿]*)[uU](.*)'
            result = re.search(pattern, title)
            if result is None:
                return None
    
            currentDeposit = helpp.to_num_new(result.group(5))
    
            depositUnit = result.group(6)
            if depositUnit == "百":
                currentDeposit *= 100
            elif depositUnit == "千":
                currentDeposit *= 1000
            elif depositUnit == "万":
                currentDeposit *= 10000
    
            currentDeposit = helpp.to_num_new(float(currentDeposit - decreaseDeposit))

            prefix = "公群"
            title_new = "%s%s%s%s【办理押金下发中】已押%s%sU【+暂冻%sU】%s" % (prefix, result.group(1), result.group(2), result.group(3), result.group(4), helpp.num_strip_zero(currentDeposit), helpp.num_strip_zero(decreaseDeposit), result.group(7))
            setGroupTitle(bot_url, group_tg_id, title_new, title)
            
        return
    
    
    if text.startswith("公群减押"):
        # 给非官方管理，空管理
        official = db.official_one(user_tg_id)
        if official:
            group_boss = db.group_admin_title_one(group_tg_id, 1)
    
            pattern = r'公群减押\s*(\d+\.?\d?)\s*[uU]'
            result = re.search(pattern, text)
            if result is None:
                return None
    
            decreaseDeposit = helpp.to_num_new(result.group(1))
    
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '本群办理减押中，如有纠纷或未完成交易的，请2小时内及时联系我申报！', pin=True)
    
            pattern = r'公群(\s*)(\d+)(.*)已押(\s*)([\d\.]*)([百千万亿]*)[uU](.*)'
            result = re.search(pattern, title)
            if result is None:
                return None
    
            currentDeposit = helpp.to_num_new(result.group(5))
            depositUnit = result.group(6)
            if depositUnit == "百":
                currentDeposit *= 100
            elif depositUnit == "千":
                currentDeposit *= 1000
            elif depositUnit == "万":
                currentDeposit *= 10000
    
            currentDeposit = helpp.to_num_new(float(currentDeposit - decreaseDeposit))

            prefix = "公群"
            title_new = "%s%s%s%s【办理减押中】已押%s%sU【+暂冻%sU】%s" % (prefix, result.group(1), result.group(2), result.group(3), result.group(4), helpp.num_strip_zero(currentDeposit), helpp.num_strip_zero(decreaseDeposit), result.group(7))
            setGroupTitle(bot_url, group_tg_id, title_new, title)

            net.deleteMessages(bot_url, group_tg_id, [msg_tg_id])
    
            if group_boss is not None:
                net.sendMessageOne(bot_url, group_tg_id, '@%s 请提供下押原地址' % group_boss['username'])
        
        return
    
    
    if group_flag == 2 and text.startswith("下管理"):
        bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        
        official = db.official_one(user_tg_id)
        if not official:
            return
        
        admin = None
        if reply_user_tg_id is not None and int(reply_user_tg_id) > 0:
            admin = db.group_admin_one_no_cache(group_tg_id, reply_user_tg_id)
        else:
            temp = text.replace("下管理", "")
            temp = temp.replace(" ", "")
            if assist.is_number(temp):
                admin = db.group_admin_one_no_cache(group_tg_id, temp)
            
        if admin is None:
            return net.sendMessageOne(bot_url, group_tg_id, "该管理不存在")
        else:
            flag = net.remove_admin(bot_url, group_tg_id, admin['user_id'])
            if flag:
                net.sendMessageOne(bot_url, group_tg_id, "成功")

        return
    
    if text.startswith("#工号") and reply_message_tg_id > 0:
        official = db.official_one(user_tg_id)
        if not official:
            return
        
        botUrl = helpp.get_bot_url(group_tg_id, 1, True)
        pattern = r'#工号\s*(\d+)\s*(下押|减押|下发)\s*([\d\.]*)(u|U|美金|汇旺u|汇旺U)'
        result = re.search(pattern, text)
        if result is None:
            return net.sendMessageOne(botUrl, group_tg_id, '格式不正确', msg_tg_id)

        workNum = result.group(1)
        actType = result.group(2)
        actAmount = helpp.to_num_new(result.group(3))
        actUnit = result.group(4)

        if actType != '下押' and actAmount == 0:
            return net.sendMessageOne(botUrl, group_tg_id, '缺少%s金额' % actType, msg_tg_id)

        pattern = r'公群\s*(\d+).*已押\s*([\d\.]*)([百千万亿]*)(u|U|美金)(.*)'
        result = re.search(pattern, title)
        if result is None:
            return

        groupNum = result.group(1)
        currentDeposit = helpp.to_num_new(result.group(2))

        depositShort = result.group(3)
        if depositShort == "百":
            currentDeposit *= 100
        elif depositShort == "千":
            currentDeposit *= 1000
        elif depositShort == "万":
            currentDeposit *= 10000
        elif depositShort == "亿":
            currentDeposit *= 100000000

        totalDeposit = currentDeposit

        pattern = r'暂冻\s*(\d+\.?\d?)([百千万亿]*)(u|U|美金)'
        result = re.search(pattern, title)
        if result is not None:
            currentDeposit = helpp.to_num_new(result.group(1))
            depositShort = result.group(2)
            if depositShort == "百":
                currentDeposit *= 100
            elif depositShort == "千":
                currentDeposit *= 1000
            elif depositShort == "万":
                currentDeposit *= 10000
            elif depositShort == "亿":
                currentDeposit *= 100000000

            totalDeposit += currentDeposit

        pattern = r'封存\s*(\d+\.?\d?)([百千万亿]*)(u|U|美金)'
        result = re.search(pattern, title)
        if result is not None:
            currentDeposit = helpp.to_num_new(result.group(1))
            depositShort = result.group(2)
            if depositShort == "百":
                currentDeposit *= 100
            elif depositShort == "千":
                currentDeposit *= 1000
            elif depositShort == "万":
                currentDeposit *= 10000
            elif depositShort == "亿":
                currentDeposit *= 100000000

            totalDeposit += currentDeposit

        if actAmount == 0:
            actAmount = totalDeposit

        if actAmount > totalDeposit:
            return net.sendMessageOne(botUrl, group_tg_id, '操作金额超出押金')
            
        actAmount = actAmount - 3
        actAmountStr = str(actAmount).rstrip('0')
        actAmountStr = actAmountStr.rstrip('.')

        boss = db.group_admin_title_one(group_tg_id, 1)
        bossUsername = ''
        if boss is not None:
            bossUsername = "@" + boss['username']

        orderNum = datetime.datetime.now().strftime('%Y%m%d%H%M%S%f')
        msg = '''
#编号 GQ%s
#工号 %s
#群号 公群 %s
#用户名 %s
#手续费 3%s
#%s %s%s
#地址 %s
        ''' % (orderNum, workNum, groupNum, bossUsername, actUnit, actType, actAmountStr, actUnit, reply_text)
        
        return net.sendMessageOne(botUrl, group_tg_id, msg)

    if text == "删除" and reply_message_tg_id > 0:
        ope_flag = False
        notice_flag = False
        official = db.official_one(user_tg_id)
        if official:
            ope_flag = True
        else:
            is_admin = db.group_admin_one(group_tg_id, user_tg_id)
            if is_admin:
                ope_flag = True
                
            pattern = r'[\d一二三四五六七八九十百干万卡码]+'
            result = re.search(pattern, reply_text)
            if result is not None:
                notice_flag = True
        
        if ope_flag:
            bot_url = helpp.get_bot_url(group_tg_id, 2, True)
            
            net.deleteMessageOne(bot_url, group_tg_id, reply_message_tg_id)
            net.deleteMessageOne(bot_url, group_tg_id, msg_tg_id)
            
            if notice_flag:
                helpp.noticeForDeleted(bot_url, group_tg_id)
            
        return

    if text[0:2] == "禁言":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 2, True)
            
            if len(entity_user_tg_ids) > 0:
                for entity_user_tg_id in entity_user_tg_ids:
                    flag, description = net.restrictChatMemberWrap(bot_url, group_tg_id, entity_user_tg_id)
                    if flag:
                        db.user_group_new_update_new(group_tg_id, entity_user_tg_id, 2, 1, 2, 1)
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                    else:
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
            elif len(entity_usernames) > 0:
                for entity_username in entity_usernames:
                    user = db.user_one_by_username(entity_username)
                    if user is not None:
                        o = db.official_one(user["tg_id"])
                        if o:
                            info = "%s 是官方账号无法操作" % entity_username
                            net.sendMessageOne(bot_url, group_tg_id, info, msg_tg_id)
                            return
                        flag, description = net.restrictChatMemberWrap(bot_url, group_tg_id, user["tg_id"])
                        if flag:
                            db.user_group_new_update_new(group_tg_id, user["tg_id"], 2, 1, 2, 1)
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                        else:
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
                            
        return
    
    if text[0:2] == "解禁":
        ope_flag = False
        official = db.official_one(user_tg_id)
        if official:
            ope_flag = True
        else:
            is_admin = db.group_admin_one(group_tg_id, user_tg_id)
            if is_admin:
                ope_flag = True
        
        # official = db.official_one(user_tg_id)
        if ope_flag:
            bot_url = helpp.get_bot_url(group_tg_id, 2)
            
            if len(entity_user_tg_ids) > 0:
                for entity_user_tg_id in entity_user_tg_ids:
                    flag, description = net.cancelRestrictChatMemberWrap(bot_url, group_tg_id, entity_user_tg_id)
                    if flag:
                        db.user_group_new_update_new(group_tg_id, entity_user_tg_id, 2, 1, 1, 1)
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                        
                        flag, description = net.unbanChatMemberWrap(bot_url, group_tg_id, entity_user_tg_id)
                    else:
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
            elif len(entity_usernames) > 0:
                for entity_username in entity_usernames:
                    user = db.user_one_by_username(entity_username)
                    if user is not None:
                        o = db.official_one(user["tg_id"])
                        if o:
                            info = "%s 是官方账号无法操作" % entity_username
                            net.sendMessageOne(bot_url, group_tg_id, info, msg_tg_id)
                            return
                        flag, description = net.cancelRestrictChatMemberWrap(bot_url, group_tg_id, user["tg_id"])
                        if flag:
                            db.user_group_new_update_new(group_tg_id, user["tg_id"], 2, 1, 1, 1)
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                            
                            flag, description = net.unbanChatMemberWrap(bot_url, group_tg_id, user["tg_id"])
                        else:
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
                            
        return
    
    if text[0:2] == "踢出":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 2, True)
            
            if len(entity_user_tg_ids) > 0:
                for entity_user_tg_id in entity_user_tg_ids:
                    flag, description = net.banChatMemberWrap(bot_url, group_tg_id, entity_user_tg_id)
                    if flag:
                        db.user_group_new_update_new(group_tg_id, entity_user_tg_id, 2, 2, 1, 2)
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                    else:
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
            elif len(entity_usernames) > 0:
                for entity_username in entity_usernames:
                    user = db.user_one_by_username(entity_username)
                    if user is not None:
                        o = db.official_one(user["tg_id"])
                        if o:
                            info = "%s 是官方账号无法操作" % entity_username
                            net.sendMessageOne(bot_url, group_tg_id, info, msg_tg_id)
                            return
                        flag, description = net.banChatMemberWrap(bot_url, group_tg_id, user["tg_id"])
                        if flag:
                            db.user_group_new_update_new(group_tg_id, user["tg_id"], 2, 2, 1, 2)
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                        else:
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
                            
        return
    
    if text[0:2] == "解封":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 2, True)
            
            if len(entity_user_tg_ids) > 0:
                for entity_user_tg_id in entity_user_tg_ids:
                    flag, description = net.unbanChatMemberWrap(bot_url, group_tg_id, entity_user_tg_id)
                    if flag:
                        db.user_group_new_update_new(group_tg_id, entity_user_tg_id, 2, 2, 1, 1)
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                    else:
                        net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
            elif len(entity_usernames) > 0:
                for entity_username in entity_usernames:
                    user = db.user_one_by_username(entity_username)
                    if user is not None:
                        o = db.official_one(user["tg_id"])
                        if o:
                            info = "%s 是官方账号无法操作" % entity_username
                            net.sendMessageOne(bot_url, group_tg_id, info, msg_tg_id)
                            return
                        flag, description = net.unbanChatMemberWrap(bot_url, group_tg_id, user["tg_id"])
                        if flag:
                            db.user_group_new_update_new(group_tg_id, user["tg_id"], 2, 2, 1, 1)
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), msg_tg_id)
                        else:
                            net.sendMessageOne(bot_url, group_tg_id, template.msg_error(), msg_tg_id)
                            
        return
    
    if text.find("设置公群群名") >= 0:
        text_temp = text
        text_temp = text_temp.replace("设置公群群名", "")
        text_temp = text_temp.replace("\n", "")
        
        title_old = title
        title_new = text_temp

        title_new = title_new.replace("土豆公群", "公群")
        
        num_old = -1
        num_new = -1

        try:
            pattern = re.compile("公群(\d*)")
            title_old_temp = title_old.replace(" ", "")
            result = re.search(pattern, title_old_temp)
            if result is not None:
                num_old = int(result.group(1))
                
            pattern = re.compile("公群(\d*)")
            title_new_temp = title_new.replace(" ", "")
            result = re.search(pattern, title_new_temp)
            if result is not None:
                num_new = int(result.group(1))
        except Exception as e:
            print(e)
            pass
    
        if num_old < 0 or num_new < 0:
            return
        
        official = db.official_one(user_tg_id)
        if not official:
            return
        
        bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        
        if num_old == num_new and num_new > 0:
            flag = net.setChatTitle(bot_url, group_tg_id, title_new)
            if flag:
                net.sendMessageOne(bot_url, group_tg_id, "修改成功")
                net.deleteMessagesWrap(bot_url, group_tg_id, [msg_tg_id])

                db_redis.checkChangeTitle_set({
                    "type": "change_title",
                    "chat_id": group_tg_id,
                    "new_chat_title": title_new,
                    "old_chat_title": title_old,
                })
                
                # print("sj change_title %s %s" % (group_tg_id, title_new))
                
                db_redis.sj_msg_set({
                    "group_tg_id": group_tg_id,
                    "created_at_timestamp": assist.get_current_timestamp(),
                    "created_at": assist.get_current_time(),
                    "title_new": title_new,
                })
            else:
                net.sendMessageOne(bot_url, group_tg_id, "修改失败，请稍后重试")
        else:
            net.sendMessageOne(bot_url, group_tg_id, "前后群编号不同，请在后台修改")
            
        return
    
    if text == "显示公群群名":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)

            title = title.replace("土豆公群", "公群")
            
            net.sendMessageOne(bot_url, group_tg_id, title, msg_tg_id)
            
        return
    
    if reply_message_tg_id > 0:
        if text == "置顶" or text == "取消置顶" or text == "设置简介":
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
                
                if text == "置顶":
                    net.pinChatMessage(bot_url, group_tg_id, reply_message_tg_id)
                    db_redis.checkPinMessage_set({
                        "chat_id": group_tg_id,
                        "text": reply_text,
                    })
                if text == "取消置顶":
                    net.unpinChatMessage(bot_url, group_tg_id, reply_message_tg_id)
                if text == "设置简介":
                    net.setChatDescription(bot_url, group_tg_id, reply_text)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_ok(), reply_message_tg_id)
        
            return
    
    # entity_usernames = assist.unique_list(entity_usernames)
    # if len(entity_usernames) > 0:
    #     official_num = 0
        
    #     for entity_username in entity_usernames:
    #         user = db.official_one_by_username(entity_username)
    #         if user is not None:
    #             official_num = official_num + 1
                
    #     if official_num > 0:
    #         current_timestamp = assist.get_current_timestamp()
            
    #         num = 0
    #         msgs = helpp.at_official_set_get(group_tg_id, user_tg_id, created_at_timestamp)
    #         for msg_created_at_timestamp in msgs:
    #             if int(msg_created_at_timestamp) > current_timestamp - 180:
    #                 num = num + 1
                    
    #         if num > 3:
    #             bot_url = helpp.get_bot_url(group_tg_id, 1)
                
    #             net.send_and_delete_last(bot_url, group_tg_id, "小二正在火速赶来，请客官稍安勿躁，不要短时间连续@。", "at_official_180_3")
        
    #     if official_num >= 2:
    #         bot_url = helpp.get_bot_url(group_tg_id, 1)
            
    #         net.send_and_delete_last(bot_url, group_tg_id, "请只@一位负责处理该事务的工作人员，不要同时@多个工作人员，以免多个工作人员都前来围观，造成资源浪费111。", "at_official_2")
        
    if text == "恢复权限":
        # 给非官方管理，4个权限
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            admins = db.get_group_not_official_admin(group_tg_id)
            admins_empty_num = 0
            admins_empty_num_ok = 0
            
            for admin_item in admins:
                admins_empty_num = admins_empty_num + 1 
                
                flag = net.recover_admin(bot_url, group_tg_id, admin_item["user_id"])
                if flag:
                    admins_empty_num_ok = admins_empty_num_ok + 1
                
            info = "成功"
            if admins_empty_num != admins_empty_num_ok:
                info = "部分管理操作失败，请重试"
                
            m_id = net.sendMessageOne(bot_url, group_tg_id, info)
            # time.sleep(3)
            # net.deleteMessageOne(bot_url, group_tg_id, m_id)
            
        return
    
    
    if text.startswith("恢复权限"):
        level = text.replace("恢复权限", "")
        if level == "":
            level = 0
        else:
            level = int(level)

        # 给非官方管理，4个权限
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)

            admins = db.get_group_not_official_admin(group_tg_id)
            admins_empty_num = 0
            admins_empty_num_ok = 0

            for admin_item in admins:
                admins_empty_num = admins_empty_num + 1

                flag = net.recover_admin_new(bot_url, group_tg_id, admin_item["user_id"], level)
                if flag:
                    admins_empty_num_ok = admins_empty_num_ok + 1

            info = "成功"
            if admins_empty_num != admins_empty_num_ok:
                info = "部分管理操作失败，请重试"

            m_id = net.sendMessageOne(bot_url, group_tg_id, info)
            # time.sleep(3)
            # net.deleteMessageOne(bot_url, group_tg_id, m_id)

        return

    
    if text == "回收权限":
        # 给非官方管理，空管理
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            admins = db.get_group_not_official_admin(group_tg_id)

            admins_empty_num = 0
            admins_empty_num_ok = 0
            
            for admin_item in admins:
                admins_empty_num = admins_empty_num + 1 
                
                flag = net.promote_empty_admin(bot_url, group_tg_id, admin_item["user_id"])
                if flag:
                    admins_empty_num_ok = admins_empty_num_ok + 1
                
            info = "成功"
            if admins_empty_num != admins_empty_num_ok:
                info = "部分管理操作失败，请重试"
                
            m_id = net.sendMessageOne(bot_url, group_tg_id, info)
            # time.sleep(3)
            # net.deleteMessageOne(bot_url, group_tg_id, m_id)
            
        return
    
    if text == "回收管理":
        # 移除非官方 管理
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            admins = db.get_group_not_official_admin(group_tg_id)
            admins_empty_num = 0
            admins_empty_num_ok = 0
            
            for admin_item in admins:
                admins_empty_num = admins_empty_num + 1 
                
                flag = net.remove_admin(bot_url, group_tg_id, admin_item["user_id"])
                if flag:
                    admins_empty_num_ok = admins_empty_num_ok + 1
                
            info = "成功"
            if admins_empty_num != admins_empty_num_ok:
                info = "部分管理操作失败，请重试"
                
            m_id = net.sendMessageOne(bot_url, group_tg_id, info)
            # time.sleep(3)
            # net.deleteMessageOne(bot_url, group_tg_id, m_id)
            
        return
    
    if text == "设置群老板" and int(reply_user_tg_id) > 0:
        custom_title = "本公群老板，小心骗子假冒"
        
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        
            group_admin_title = db.group_admin_title_one(group_tg_id, 1)
            if group_admin_title is not None:
                net.sendMessageOne(bot_url, group_tg_id, "设置失败，群内已有群老板")
                return
        
            flag = net.promote_admin_title(bot_url, group_tg_id, reply_user_tg_id, custom_title)
            if flag:
                db.group_admin_save(group_tg_id, reply_user_tg_id, custom_title)
                net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
            else:
                net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                            
        return

    if text.find("设置群老板") == 0:
        text_temp = text
        text_temp = text_temp.replace("设置群老板", "")
        text_temp = text_temp.replace(" ", "")
        
        if assist.is_number(text_temp):
            user_tg_id_temp = text_temp
            custom_title = "本公群老板，小心骗子假冒"
            
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
                flag = net.promote_admin_title(bot_url, group_tg_id, user_tg_id_temp, custom_title)
                if flag:
                    db.group_admin_save(group_tg_id, user_tg_id_temp, custom_title)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
                else:
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                    
            return

    if text == "设置业务员" and int(reply_user_tg_id) > 0:
        custom_title = "本公群业务员，小心骗子假冒"
        
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        
            group_admin = db.get_group_admin_one1220(group_tg_id, reply_user_tg_id)
            if group_admin is not None and group_admin["custom_title"] == "本公群老板，小心骗子假冒":
                net.sendMessageOne(bot_url, group_tg_id, "操作无效，用户身份为本群群老板")
                return

            flag = net.promote_admin_title(bot_url, group_tg_id, reply_user_tg_id, custom_title)
            if flag:
                db.group_admin_save(group_tg_id, reply_user_tg_id, custom_title)
                net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
            else:
                net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                            
        return
    
    if text.find("设置业务员") == 0:
        text_temp = text
        text_temp = text_temp.replace("设置业务员", "")
        text_temp = text_temp.replace(" ", "")
        
        if assist.is_number(text_temp):
            user_tg_id_temp = text_temp
            custom_title = "本公群业务员，小心骗子假冒"
            
            official = db.official_one(user_tg_id)
            if official:
                bot_url = helpp.get_bot_url(group_tg_id, 1, True)
                
                group_admin = db.get_group_admin_one1220(group_tg_id, user_tg_id_temp)
                if group_admin is not None and group_admin["custom_title"] == "本公群老板，小心骗子假冒":
                    net.sendMessageOne(bot_url, group_tg_id, "操作无效，用户身份为本群群老板")
                    return

                flag = net.promote_admin_title(bot_url, group_tg_id, user_tg_id_temp, custom_title)
                if flag:
                    db.group_admin_save(group_tg_id, user_tg_id_temp, custom_title)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_ok())
                else:
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                    
            return
    
    if text == "显示管理":
        admin = db.group_admin_one(group_tg_id, user_tg_id)
        if not admin:
            return

        admins = db.group_admin_one_all(group_tg_id)
        
        # print(admins)
        
        officialTgIds = db.official_all_tgIds()

        boss = []
        salesman = []
        for admin in admins:
            if admin['user_id'] in officialTgIds:
                continue

            if admin['custom_title'] == '本公群老板，小心骗子假冒':
                boss.append(admin['username'])
                continue

            if admin['custom_title'] == '本公群业务员，小心骗子假冒':
                salesman.append(admin['username'])
                continue

        content = "本群管理\n"

        if len(boss) > 0:
            content += "\n群老板：@%s" % (' @'.join(boss))

        if len(salesman) > 0:
            content += "\n业务员：@%s" % (' @'.join(salesman))

        bot_url = helpp.get_bot_url(group_tg_id, 1, True)
        net.sendMessageOne(bot_url, group_tg_id, content)

       
    if text == "开启权限":
        official = db.official_one(user_tg_id)

        if int(group_tg_id) == -1002164705111:
            print(user_tg_id)
            print(official)

        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            # print("open %s %s %s" % (group_tg_id, user_tg_id, fullname))
            
            if fullname.find("交易") > 0:
                flag = net.promote_admin(bot_url, group_tg_id, user_tg_id, False)
            else:
                flag = net.promote_admin4(bot_url, group_tg_id, user_tg_id)
            
            if flag:
                db.group_admin_save(group_tg_id, user_tg_id)
                
                message_id = net.sendMessageOne(bot_url, group_tg_id, "开启成功")
                
                # time.sleep(3)
                
                # net.deleteMessageOne(bot_url, group_tg_id, msg_tg_id)
                # net.deleteMessageOne(bot_url, group_tg_id, message_id)
                
        return
    
    if text == "上课" or text == "开群":
        admin = db.group_admin_one(group_tg_id, user_tg_id)
        if admin:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            
            if title.find("暂停") > 0 or title.find("纠纷") > 0 or title.find("退押") > 0 or title.find("转押") > 0 or title.find("业务变更中") > 0:
                net.send_and_delete_last(bot_url, group_tg_id, "当前公群处于暂停交易状态，擅自交易后果自负，请群老板或业务员处理完相关事务后再重新开群", "shangke")
            else:
                flag = net.setChatPermissions(bot_url, group_tg_id, True)
                if flag:
                    db.group_set_open_status(group, 1)
                    net.sendMessageOne(bot_url, group_tg_id, template.msg_group_open(group["is_yinliu"]))
                else:
                    message_id = net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                    # time.sleep(1)
                    # net.deleteMessageOne(bot_url, group_tg_id, message_id)
                    
        return
        
    if text == "下课" or text == "关群":
        admin = db.group_admin_one(group_tg_id, user_tg_id)
        if admin:
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)

            flag = net.setChatPermissions(bot_url, group_tg_id, False)
            if flag:
                db.group_set_open_status(group, 2)
                # net.sendMessageOneWithBtn(bot_url, group_tg_id, template.msg_group_close(group["is_yinliu"]), template.btn_group_close())
                
                net.send_btn_and_delete_last(bot_url, group_tg_id, template.msg_group_close(group["is_yinliu"]), template.btn_group_close(group_tg_id), "xiake")
            else:
                message_id = net.sendMessageOne(bot_url, group_tg_id, template.msg_error())
                # time.sleep(1)
                # net.deleteMessageOne(bot_url, group_tg_id, message_id)
                
        return
    
    # if text[0:5] == "设置进群语":
    #     info = text[5:]
    #     if len(info) > 0:
    #         official = db.official_one(user_tg_id)
    #         if official:
    #             bot_url = helpp.get_bot_url(group_tg_id, 1)
                
    #             db.group_set_welcome_info(group["id"], info)
    #             net.sendMessageOne(bot_url, group_tg_id, template.msg_group_set_welcome_info(group["title"], info))
                
    #     return

    # if text == "显示进群语":
    #     official = db.official_one(user_tg_id)
    #     if official:
    #         bot_url = helpp.get_bot_url(group_tg_id, 1)
            
    #         net.sendMessageOne(bot_url, group_tg_id, template.msg_group_show_welcome_info(group["title"], group["welcome_info"]))
    #     return

    # if text == "关闭进群语":
    #     official = db.official_one(user_tg_id)
    #     if official:
    #         db.group_close_welcome_info(group["id"])
            
    #         bot_url = helpp.get_bot_url(group_tg_id, 1, True)

    #         net.sendMessageOne(bot_url, group_tg_id, template.msg_group_close_welcome_info())
            
    #     return
    
    if text.find("设置欢迎语") == 0:
        text_temp = text
        text_temp = text_temp.replace("设置欢迎语", "")
    
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 2)
        
            if len(text_temp) > 40 or text_temp.count("\n") > 2:
                net.sendMessageOne(bot_url, group_tg_id, "欢迎语不符合规定，请重新设置", msg_tg_id)
                return
            
            db.group_set_welcome_info(group["id"], text_temp)
            
            net.sendMessageOne(bot_url, group_tg_id, template.msg_group_set_welcome_info("", text_temp), msg_tg_id)
            
        return

    if text == "显示欢迎语":
        official = db.official_one(user_tg_id)
        if official:
            bot_url = helpp.get_bot_url(group_tg_id, 2)
            
            net.sendMessageOne(bot_url, group_tg_id, template.msg_group_show_welcome_info("", group["welcome_info"]), msg_tg_id)
            
        return
    
    if text == "开启删媒体":
        admin = db.group_admin_one(group_tg_id, user_tg_id)
        if admin:
            db.group_set_media_clean(group_tg_id, 1)
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '操作成功', msg_tg_id)

    if text == "关闭删媒体":
        admin = db.group_admin_one(group_tg_id, user_tg_id)
        if admin:
            db.group_set_media_clean(group_tg_id, 2)
            bot_url = helpp.get_bot_url(group_tg_id, 1, True)
            net.sendMessageOne(bot_url, group_tg_id, '操作成功', msg_tg_id)

    
    # if text == "真假公群":
    #     if group_flag == 2 or group_flag == 4:
    #         bot_url = helpp.get_bot_url(group_tg_id, 1)
            
    #         net.sendMessageOne(bot_url, group_tg_id, template.msg_check_group_true(), msg_tg_id)
        
    #     return
    
    # if group_flag == 2 and group["business_type"] == 10:
    #     flag = db_redis.user_reply_text_get(group_tg_id, user_tg_id)
    #     if flag is None:
    #         reply_data = db.reply_text_get()
    #         if reply_data is not None:
    #             reply_data_key = reply_data["keyy"]
    #             reply_data_val = reply_data["val"]
                
    #             reply_data_key = reply_data_key.split(",")
                
    #             for item in reply_data_key:
    #                 if len(item) > 0:
    #                     if text.find(item) >= 0:
    #                         bot_url = helpp.get_bot_url(group_tg_id, 1)
                            
    #                         net.sendMessageOne(bot_url, group_tg_id, reply_data_val, msg_tg_id)
                            
    #                         db_redis.user_reply_text_set(group_tg_id, user_tg_id)
                                
    #                         return

