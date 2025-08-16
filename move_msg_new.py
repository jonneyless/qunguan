from datetime import datetime, timedelta
import pymysql

a_host="huione.cloud"
a_user="jony"
a_password="kzv@unf9mux.VFK_avj"


# === 配置源数据库 ===
SOURCE_DB = {
    'host': a_host,
    'user': 'jony',
    'password': a_password,
    'database': 'welcome',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# === 配置目标数据库 ===
TARGET_DB = {
    'host': a_host,
    'user': 'jony',
    'password': a_password,
    'database': 'aaa_welcome_back',
    'charset': 'utf8mb4'
}

TABLE_NAME = 'msg'
TABLE_NAME_new = 'msg_%s'
BATCH_SIZE = 1000


def get_cutoff_date():
    """返回前一天日期的字符串（用于created_at <）"""
    return (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')


def migrate_messages():
    cutoff_date = get_cutoff_date()
    print(f"📦 开始迁移数据：搬运 {cutoff_date} 之前的数据")

    source_conn = pymysql.connect(**SOURCE_DB)
    target_conn = pymysql.connect(**TARGET_DB)

    try:
        with source_conn.cursor() as source_cursor, target_conn.cursor() as target_cursor:
            while True:
                source_cursor.execute(f"""
                    SELECT id, chat_id, user_id, message_id, info, flag, created_at
                    FROM {TABLE_NAME}
                    WHERE created_at < %s
                    ORDER BY id ASC
                    LIMIT %s
                """, (cutoff_date, BATCH_SIZE))
                
                rows = source_cursor.fetchall()
                if not rows:
                    print("✅ 没有更多数据可搬运")
                    break

                groups = {}
                for row in rows:
                    group_id = int(row.get('chat_id'))
                    groupKey = (abs(group_id) % 5)
                    if groupKey not in groups:
                        groups[groupKey] = []

                    groups[groupKey].append(row)

                try:
                    for groupKey in groups:
                        table_name = TABLE_NAME_new % groupKey

                        # 批量插入（不带id）
                        insert_sql = f"""
                            INSERT INTO {table_name} (chat_id, user_id, message_id, info, flag, created_at)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        """
                        values = [
                            (
                                row.get('chat_id'),        # ✅ 确保取出 chat_id
                                row.get('user_id'),
                                row.get('message_id'),
                                row.get('info'),
                                row.get('flag'),
                                row.get('created_at')
                            ) for row in groups[groupKey]
                        ]

                        try:
                            target_cursor.executemany(insert_sql, values)
                            target_conn.commit()
                        except Exception as insert_error:
                            print(f"❌ 插入失败：{insert_error}")
                            print("⚠️ 终止迁移，未删除任何源数据。")
                            raise insert_error
                except Exception as insert_error:
                    break

                # 成功后删除原数据
                id_list = [r['id'] for r in rows]
                delete_sql = f"DELETE FROM {TABLE_NAME} WHERE id IN ({','.join(['%s'] * len(id_list))})"
                source_cursor.execute(delete_sql, id_list)
                source_conn.commit()
                
                print(f"成功搬运并删除 {len(rows)} 条记录")

    except Exception as e:
        print(f"全局异常：{e}")
    finally:
        source_conn.close()
        target_conn.close()
        print("数据搬运结束")


if __name__ == '__main__':
    migrate_messages()

