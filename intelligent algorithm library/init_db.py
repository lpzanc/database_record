import pymysql

def init_database():
    conn = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='123456',
        database='data_s',
        charset='utf8mb4'
    )
    cursor = conn.cursor()

    # 创建Categories表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Categories (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 创建Records表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Records (
        id INT AUTO_INCREMENT PRIMARY KEY,
        category_id INT,
        category VARCHAR(100) NOT NULL,
        scene_name VARCHAR(200) NOT NULL,
        scene_desc TEXT,
        dataset_link VARCHAR(500),
        dataset_desc TEXT,
        algo_type VARCHAR(100),
        pc_result_img_1 VARCHAR(500),
        pc_result_img_2 VARCHAR(500),
        pc_accuracy_img VARCHAR(500),
        map_avl VARCHAR(50),
        board_raw_img VARCHAR(500),
        board_pt_img VARCHAR(500),
        board_bin_img VARCHAR(500),
        board_pref TEXT,
        board_log_img VARCHAR(500),
        bin_location VARCHAR(500),
        remark_text TEXT,
        remark_img VARCHAR(500),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES Categories(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 创建索引（忽略已存在的索引错误）
    try:
        cursor.execute('CREATE INDEX idx_records_category ON Records(category)')
    except:
        pass
    try:
        cursor.execute('CREATE INDEX idx_records_scene_name ON Records(scene_name)')
    except:
        pass

    # 插入初始类别数据
    categories = [
        '智慧交通与车辆',
        '工业制造与电力',
        '国防与边境安全',
        '智慧城市与公共安全',
        '智慧农业与林业',
        '基建与工程安全',
        '文化遗产与教育娱乐',
        '医疗健康领域'
    ]

    for name in categories:
        try:
            cursor.execute('INSERT IGNORE INTO Categories (name) VALUES (%s)', (name,))
        except Exception as e:
            print(f"插入 {name} 失败: {e}")

    conn.commit()

    # 验证数据
    cursor.execute('SELECT id, name FROM Categories')
    rows = cursor.fetchall()
    print('成功插入的类别数据:')
    for r in rows:
        print(f'{r[0]}: {r[1]}')

    conn.close()
    print('数据库初始化完成!')

if __name__ == '__main__':
    init_database()