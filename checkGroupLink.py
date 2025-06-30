import time

import helpp
from lib.db import getAllGroupsNoLink, updateGroupLink
from net import getChatNew

groups = getAllGroupsNoLink()
print("no link count: %s" % len(groups))
for group in groups:
    groupId = group['chat_id']
    bot_url = helpp.get_bot_url(groupId, 2)
    data = getChatNew(bot_url, groupId)
    if 'ok' in data and data['ok'] and 'invite_link' in data['result']:
        print("update: %s" % groupId)
        updateGroupLink(groupId, data['result']['invite_link'])

    time.sleep(5)