import json
import time

import helpp
from lib import db_redis, db
from lib.db import setKeywordReplyRecord
from templateReply import *
from net import sendVideoOne, sendMessageOneWithBtn, deleteMessages, sendPhotoOne

admin_url = "https://qaz123.fsa2.xyz/"


def keyword_reply(item):
    if db_redis.reply_repeat_check(item["chat_id"], item["reply"]["keyword"]):
        return

    chatId = item["chat_id"]
    userId = item["tg_id"]
    text = item["text"]
    messageId = item["message_id"]
    keyword = item["reply"]["keyword"]

    senderType = -1
    if db.official_one(userId):
        senderType = 1

    if senderType != 1:
        return

    db_redis.set_reply_repeat(chatId, keyword)

    last = db.getLastKeywordReplyRecord(chatId, keyword)
    if last is None or int(last['created_at']) < (int(time.time()) - 180):
        botUrl = helpp.get_bot_url(chatId, 2)

        replyMsgIds = []
    
        if text == "提醒":
            msgId1 = sendMessageOneWithBtn(botUrl, chatId, tixing1(), None)
            msgId2 = sendMessageOneWithBtn(botUrl, chatId, tixing2(), None)
            msgId3 = sendMessageOneWithBtn(botUrl, chatId, tixing3(), None)
            msgId4 = sendMessageOneWithBtn(botUrl, chatId, tixing4(), None)
            
            msgId5 = sendMessageOneWithBtn(botUrl, chatId, tixing5(), btn_tixing5())
            
            
            msgId6 = sendMessageOneWithBtn(botUrl, chatId, tixing6(), None)
            msgId7 = sendMessageOneWithBtn(botUrl, chatId, tixing7(), None)
            msgId8 = sendMessageOneWithBtn(botUrl, chatId, tixing8(), None)
            
            replyMsgIds.append(msgId1)
            replyMsgIds.append(msgId2)
            replyMsgIds.append(msgId3)
            replyMsgIds.append(msgId4)
            replyMsgIds.append(msgId5)
            replyMsgIds.append(msgId6)
            replyMsgIds.append(msgId7)
            replyMsgIds.append(msgId8)
        elif text == "公群注意事项":
            msgId1 = sendMessageOneWithBtn(botUrl, chatId, zhuyi1(), btn_zhuyi1())
            # msgId2 = sendMessageOneWithBtn(botUrl, chatId, zhuyi2(), None)
            # msgId3 = sendMessageOneWithBtn(botUrl, chatId, zhuyi3(), None)
            # msgId4 = sendMessageOneWithBtn(botUrl, chatId, zhuyi4(), None)
            
            replyMsgIds.append(msgId1)
            # replyMsgIds.append(msgId2)
            # replyMsgIds.append(msgId3)
            # replyMsgIds.append(msgId4)
        elif text == "报备流程":
            msgId1 = sendMessageOneWithBtn(botUrl, chatId, baobei1(), btn_baobei())
            
            replyMsgIds.append(msgId1)
        elif text == "上押" and False:
            msgId1 = sendMessageOneWithBtn(botUrl, chatId, shangya1(), None)
            msgId2 = sendMessageOneWithBtn(botUrl, chatId, shangya2(), None)
            msgId3 = sendPhotoOne(botUrl, chatId, "https://testwelcome.fsa2.xyz/img/shangya2025.jpg", "", None)
            
            replyMsgIds.append(msgId1)
            replyMsgIds.append(msgId2)
            replyMsgIds.append(msgId3)
            
    
        setKeywordReplyRecord(chatId, keyword, messageId, replyMsgIds)

        if last is not None and last['created_at'] > (int(time.time()) - 12 * 3600):
            messageIds = json.loads(last['reply_message_ids'])
            messageIds.append(last['message_id'])

            deleteMessages(botUrl, chatId, messageIds)

