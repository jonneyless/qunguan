import logging

from environs import Env

env = Env()
env.read_env()


# ----------------------------------------------------------------------------------------------------------------------

official_bot_tg_ids = [
    2094467068, # qunguan
    5928074822, # 报备
    6245957008, # qunguan备用
]

# ----------------------------------------------------------------------------------------------------------------------

mysqlInfo = {
    "host": env.str("DB_HOST", "127.0.0.1"),
    "db": env.str("DB_DATABASE", "welcome"),
    "user": env.str("DB_USER", "root"),
    "passwd": env.str("DB_PASS", "34395134c6e8c940"),
    "port": env.int("DB_PORT", 3306),
}

mysqlInfoLog = {
    "host": env.str("DB_HOST", "18.141.191.164"),
    "db": env.str("DB_DATABASE", "welcome"),
    "user": env.str("DB_USER", "welcomelog"),
    "passwd": env.str("DB_PASS", "yNiNHYZSLykpmT8e"),
    "port": env.int("DB_PORT", 3306),
}

# ----------------------------------------------------------------------------------------------------------------------


qunguan_bot_url_new = "https://api.telegram.org/bot5934378871:AAFE7Opsl4H2CigrkVcXnBl5ANxT0KF_d0c/"
qunguan_tg_id_new = 5934378871

qunguan_bot_url = "https://api.telegram.org/bot"+env.str("QG_BOT_TOKEN", "8059171257:AAGZ4bXH3tWS_-GfJAIFR1jYhdZJnKRobKU")+"/"
qunguan_tg_id = env.int("QG_BOT_TG_ID", 2094467068)

qunguan_back_bot_url = "https://api.telegram.org/bot"+env.str("QG_BACK_BOT_TOKEN", "8059171257:AAGZ4bXH3tWS_-GfJAIFR1jYhdZJnKRobKU")+"/"
qunguan_back_tg_id = env.int("QG_BACK_BOT_TG_ID", 6245957008)

# ----------------------------------------------------------------------------------------------------------------------

limit_time = 1
limit_num = 20

# ----------------------------------------------------------------------------------------------------------------------

vip_group_tg_id = -1001753191368
# svip_group_tg_id = -1001601629727
svip_group_tg_id = -1002269548227
boss_group_tg_id = -1001620186906
boss_td_group_tg_id = -1002502141172
ad_group_tg_id = -1001660660101
td_vip_group_tg_id = -1002708576004
td_vip_group_tg_id2 = -1001979955329
td_svip_group_tg_id = -1002851218997

qiuzhi_zhaopin_group_tg_id = -1001986586516

# ----------------------------------------------------------------------------------------------------------------------

official_channels = [
    "-1001624139937", # hwgq
    "-1001082308171", # gongqiu
    "-1001559203927", # daqun
    "-1001015370323", # kefu
    
    "-1001734975520", # hwgq789
    "-1001423653727", # gongqiu8
    "-1001176689162", # biz
]

# ----------------------------------------------------------------------------------------------------------------------

business_detail_types_no_limit = [
    # vip公群、待定默认、资源群
    700, # vip小公群
    701, # VIP代收类
    702, # VIP承兑类
    703, # VIP收u代付类
    1, # 待定默认
    1000, # 资源群
]

# ----------------------------------------------------------------------------------------------------------------------

limit_all_time = 60
limit_all_group_num = 10
limit_cancel_restrict = 365  # 天

# ----------------------------------------------------------------------------------------------------------------------

limit_text_len = 120
limit_text_len_bank = 400

# ----------------------------------------------------------------------------------------------------------------------

photo_limit_type_num = 3
photo_limit_time = 20
photo_limit_day = 10


limit_no_vip_restrict_time = 7
limit_no_vip_num = 20
limit_no_vip_type = 3
limit_no_vip_time = 300


photo_frequency_limit_status = 0
photo_frequency_limit_time = 1
photo_frequency_limit_quantity = 4

# ----------------------------------------------------------------------------------------------------------------------

aws_access_key_id = env.str("AWS_ACCESS_KEY_ID", "AKIAQ22ZYM2CHOZBOXUV")
aws_secret_access_key = env.str("AWS_SECRET_ACCESS_KEY", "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")
region_name = env.str("AWS_REGION_NAME", "ap-southeast-1")
bucket_name = env.str("AWS_BUCKET_NAME", "gongqun")

# ----------------------------------------------------------------------------------------------------------------------

check_words = ["验群", "担保信息", "群信息", "验下群", "验证", "驗群"]

# ----------------------------------------------------------------------------------------------------------------------

token_gongquntjbot = env.str("GQTJBOT_TOKEN", "7650235310:AAGyIgtvoParADrNwG3nZU8lv8Fprp5LpUU")

notice_group_tg_id_at_official = "-1002326696464"


logFile = env.str("LOG_FILE", 'logs/service.log')
logFormat = env.str("LOG_FORMAT", "%(asctime)s [%(levelname)s] %(message)s")
logDateFormat = env.str("LOG_DATE_FORMAT", "%Y-%m-%d %H:%M:%S")
logLevel = env.str("LOG_LEVEL", 'error')
if logLevel == "debug":
    logLevel = logging.DEBUG
elif logLevel == "info":
    logLevel = logging.INFO
elif logLevel == "error":
    logLevel = logging.ERROR
else:
    logLevel = logging.NOTSET

threadNumMaps = {
    'approve': env.int("THREAD_NUM_APPROVE", 32),
    'approveTd': env.int("THREAD_NUM_APPROVE_TD", 2),
    'callback': env.int("THREAD_NUM_CALLBACK", 4),
    'command': env.int("THREAD_NUM_COMMAND", 8),
    'danbao': env.int("THREAD_NUM_DANBAO", 1),
    'delMsg': env.int("THREAD_NUM_DEL_MSG", 1),
    'errorUser': env.int("THREAD_NUM_ERROR_USER", 8),
    'insert': env.int("THREAD_NUM_INSERT", 4),
    'msg': env.int("THREAD_NUM_MSG", 128),
    'msg48': env.int("THREAD_NUM_MSG48", 16),
    'sj': env.int("THREAD_NUM_SJ", 1),
    'sql': env.int("THREAD_NUM_SQL", 32),
    'tg': env.int("THREAD_NUM_TG", 128),
    'tgError': env.int("THREAD_NUM_TG_ERROR", 32),
    'tgOld': env.int("THREAD_NUM_TG_OLD", 128),
    'tgTest': env.int("THREAD_NUM_TG_TEST", 1),
    'user': env.int("THREAD_NUM_USER", 8),
    'userGroup': env.int("THREAD_NUM_USER_GROUP", 32),
    'userIn': env.int("THREAD_NUM_USER_IN", 8),
    'userSpecial': env.int("THREAD_NUM_USER_SPECIAL", 32),
    'forewarning': env.int("THREAD_NUM_FOREWARNING", 1),
    'keyword': env.int("THREAD_KEYWORD", 1),
}

