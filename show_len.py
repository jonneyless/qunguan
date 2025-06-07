from lib import db_redis
prefix = "qunguan_"


print("handleTg len %s" % db_redis.data_len(prefix + "TgData_qq"))
print("handleUser len %s" % db_redis.data_len("changeUserNew_qq"))
print("handleUserGroup len %s" % db_redis.data_len("changeUserGroupNew_qq"))
print("handleMsg48 len %s" % db_redis.data_len("saveMsg48_qq"))
print("handleMsg len %s" % db_redis.data_len("saveMsg_qq"))
print("handleApprove len %s" % db_redis.data_len("saveApprove_qq"))
print("handleCommand len %s" % db_redis.data_len("saveCommand_qq"))
print("handleDanbao len %s" % db_redis.data_len("saveDanbao_qq"))
print("handleSj len %s" % db_redis.data_len("saveSjMsg_qq"))
print("handleErrorUser len %s" % db_redis.data_len("qunguanErrorUser"))
print("handleTgError len %s" % db_redis.data_len(prefix + "TgData_error_qq"))
print("handleSql len %s" % db_redis.data_len(prefix + "db_log_qq"))
print("handleInsert len %s" % db_redis.data_len(prefix + "db_msg1_qq"))
print("handleUserSpceial len %s" % db_redis.data_len("changeUserNewSpecial_qq"))
print("handleCallback len %s" % db_redis.data_len("saveCallback_qq"))
