import json
import time

import requests

import net
from lib import db_redis

url = "https://api.telegram.org/bot8107033334:AAE3Qetvz1L2K3zGuQAM3T_7cb8qsdkhwV8/"


def check():
    groupIds = [
        -1002708576004,
        -1002502141172,
        -1002851218997,
        -1002269548227,
        -1002870801553,
        -1002665751021,
        -1002545155507,
        -1002618755260,
        -1002667701133,
        -1002518430276,
        -1002341267462,
        -1002487748028
    ]

    redis = db_redis.get_conn()

    for groupId in groupIds:
        print("检查 %s" % groupId)
        cacheKey = "chat:permissions:%s" % groupId
        apiUrl = url + 'getChat?chat_id=%s' % groupId
        response = requests.get(apiUrl)
        if response.status_code == 200:
            data = response.json()
            groupTitle = data['result']['title']
            permissions = data['result']['permissions']

            cacheData = redis.get(cacheKey)
            if cacheData is not None:
                cacheData = json.loads(cacheData)

                for permission in permissions:
                    if cacheData[permission] is None or cacheData[permission] != permissions[permission]:
                        status = "关闭"
                        if permissions[permission]:
                            status = "打开"
                        net.sendMessage(url, -1002576553620, "群组：%s\n权限变更：%s" % (groupTitle, status))
                        break

            redis.set(cacheKey, json.dumps(permissions), ex=1800)
        else:
            data = response.json()
            print(data)



if __name__ == '__main__':
    while True:
        check()
        time.sleep(600)
