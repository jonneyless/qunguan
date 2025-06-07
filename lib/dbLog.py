from lib import dbpoolLog
import json


OPMysql = dbpoolLog.OPMysql

# ======================================================================================================================

def log_save(sql):
    opm = OPMysql()

    result = None
    try:
        result = opm.op_update(sql)
    except Exception as e:
        print("sql %s %s" % (sql, e))
    
    opm.dispose()
    
    return result
    
    
def message_update_media(msgId, fileType, s3Path, params, chatId, message_tg_id):
    opm = OPMysql()

    sql = "insert into msg_media(msg_id, file_type, file_path, file_params, chat_id, message_id) values('%s', '%s', '%s', '%s', '%s', '%s')" % (msgId, fileType, s3Path, "", chatId, message_tg_id)

    print(sql)

    result = None
    try:
        result = opm.op_update(sql)
    except Exception as e:
        print("sql %s %s" % (sql, e))

    opm.dispose()

    return result
    
    