import os
from dotenv import load_dotenv

load_dotenv()


# ----------------------------------------------------------------------------------------------------------------------

official_bot_tg_ids = [
    2094467068, # qunguan
    5928074822, # 报备
    6245957008, # qunguan备用
]

# ----------------------------------------------------------------------------------------------------------------------

mysqlInfo = {
    "host": '127.0.0.1',
    "db": 'welcome',
    "user": 'root',
    "passwd": '34395134c6e8c940',
    "port": 3306
}

mysqlInfoLog = {
    "host": '18.141.191.164',
    "db": 'welcome',
    "user": 'welcomelog',
    "passwd": 'yNiNHYZSLykpmT8e',
    "port": 3306
}

# ----------------------------------------------------------------------------------------------------------------------

qunguan_bot_url_new = "https://api.telegram.org/bot5934378871:AAFE7Opsl4H2CigrkVcXnBl5ANxT0KF_d0c/"
qunguan_tg_id_new = 5934378871

qunguan_bot_url = "https://api.telegram.org/bot8059171257:AAGZ4bXH3tWS_-GfJAIFR1jYhdZJnKRobKU/"
qunguan_tg_id = 2094467068

qunguan_back_bot_url = "https://api.telegram.org/bot8059171257:AAGZ4bXH3tWS_-GfJAIFR1jYhdZJnKRobKU/"
qunguan_back_tg_id = 6245957008

# qunguan_bot_url = "https://api.telegram.org/bot2094467068:AAEPpPFe2mxoT8eeWeg-rMBy-ArsQ3ER87Y/"
# qunguan_tg_id = 2094467068

# qunguan_back_bot_url = "https://api.telegram.org/bot6245957008:AAFlAhO2ULFioLWlYMddSHyV5W00lkW54os/"
# qunguan_back_tg_id = 6245957008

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

aws_access_key_id = "AKIAQ22ZYM2CHOZBOXUV"
aws_secret_access_key = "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"
region_name = "ap-southeast-1"
bucket_name = "gongqun"

# ----------------------------------------------------------------------------------------------------------------------

check_words = ["验群", "担保信息", "群信息", "验下群", "验证", "驗群"]

# ----------------------------------------------------------------------------------------------------------------------

token_gongquntjbot = os.getenv("token_gongquntjbot")

notice_group_tg_id_at_official = "-1002326696464"



