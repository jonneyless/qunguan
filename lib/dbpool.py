import pymysql
from dbutils.pooled_db import PooledDB
from config import mysqlInfo, mysqlInfoLog


class OPMysql(object):
    __pool = None

    def __init__(self, flag=None):
        self.coon = OPMysql.getmysqlconn(flag)
        self.cur = self.coon.cursor(cursor=pymysql.cursors.DictCursor)
        
        
    # 数据库连接池连接
    @staticmethod
    def getmysqlconn(flag=None):
        mysqlInfo_a = mysqlInfo
        mysqlInfoLog_a = mysqlInfoLog
        
        if OPMysql.__pool is None:
            if flag is not None:
                mysqlInfo_a = mysqlInfoLog_a
            
            __pool = PooledDB(creator=pymysql, mincached=1, maxcached=20,
                              host=mysqlInfo_a['host'],
                              db=mysqlInfo_a['db'],
                              user=mysqlInfo_a['user'],
                              passwd=mysqlInfo_a['passwd'],
                              port=mysqlInfo_a['port']
                              )
            
        return __pool.connection()
    
    def op_select(self, sql, params=None):
        self.cur.execute(sql, params)
        
        return self.cur.fetchall()
    
    def op_update_with_params(self, sql, params=None):
        self.cur.execute(sql, params)
        self.coon.commit()
        lastrowid = self.cur.lastrowid
        
        return lastrowid
    
    # 插入\更新\删除
    def op_update(self, sql):
        self.cur.execute(sql)
        self.coon.commit()
        lastrowid = self.cur.lastrowid

        return lastrowid

    # 查询
    def op_select_one(self, sql):
        self.cur.execute(sql)
        select_res = self.cur.fetchone()
        return select_res

    # 查询
    def op_select_all(self, sql):
        self.cur.execute(sql)
        select_res = self.cur.fetchall()
        return select_res

    # 释放资源
    def dispose(self):
        self.coon.close()
        self.cur.close()
