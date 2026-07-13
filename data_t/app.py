import os
import base64
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from datetime import datetime
from PIL import Image as PILImage
import io

import pymysql
from pymysql.cursors import DictCursor

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# MySQL数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'scene_db',
    'charset': 'utf8mb4',
    'cursorclass': DictCursor
}

UPLOAD_FOLDER = 'static/images'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

# 表头结构
HEADER_STRUCTURE = [
    {"title": "序号", "colspan": 1},
    {"title": "类别", "colspan": 1},
    {"title": "场景名称", "colspan": 1},
    {"title": "场景说明", "colspan": 1},
    {"title": "数据集", "colspan": 2, "children": ["数据集链接", "数据集简介"]},
    {"title": "算法类型", "colspan": 1},
    {"title": "模型验证-PC端测试结果", "colspan": 2, "children": ["结果图例", "精度信息"]},
    {"title": "模型mAP", "colspan": 1},
    {"title": "模型验证-板端测试结果", "colspan": 5, "children": ["板端测试-原图", "板端测试-pt推理图", "板端测试-单核bin推理图", "板端测试-精度及推理时长", "板端测试-单核bin推理日志"]},
    {"title": "bin文件所在位置", "colspan": 1},
    {"title": "备注", "colspan": 1},
    {"title": "提交时间", "colspan": 1}
]

def get_db_connection():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)

def init_database():
    """初始化数据库表"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 创建类别表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL UNIQUE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''')
        
        # 创建场景表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scenes (
                id INT PRIMARY KEY AUTO_INCREMENT,
                category_id INT NOT NULL,
                scene_name VARCHAR(200) NOT NULL,
                scene_desc TEXT,
                dataset_link VARCHAR(500),
                dataset_desc TEXT,
                algo_type VARCHAR(100),
                pc_result_img LONGBLOB,
                pc_accuracy_img LONGBLOB,
                map_val VARCHAR(50),
                board_raw_img LONGBLOB,
                board_pt_img LONGBLOB,
                board_bin_img LONGBLOB,
                board_perf TEXT,
                board_log_img LONGBLOB,
                bin_location VARCHAR(500),
                remark_text TEXT,
                remark_img LONGBLOB,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY category_scene (category_id, scene_name),
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        print("数据库表初始化成功")
    except Exception as e:
        print(f"数据库初始化失败: {e}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(file, max_width=180, max_height=150):
    """处理图片并返回文件路径"""
    if not file or file.filename == '' or not allowed_file(file.filename):
        return None
    try:
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        ext = filename.rsplit('.', 1)[1].lower()
        new_filename = f"{timestamp}.{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, new_filename)
        
        img_pil = PILImage.open(file.stream)
        img_pil.thumbnail((max_width, max_height), PILImage.Resampling.LANCZOS)
        img_pil.save(filepath, format=ext.upper())
        
        return f"images/{new_filename}"
    except Exception as e:
        print(f"图片处理失败: {e}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM categories ORDER BY name')
        categories = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": categories}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/add_category', methods=['POST'])
def add_category():
    try:
        category = request.form.get('category')
        if not category:
            return jsonify({"status": "error", "msg": "类别名称不能为空"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        if cursor.fetchone():
            return jsonify({"status": "error", "msg": "该类别已存在"}), 400
        
        cursor.execute('INSERT INTO categories (name) VALUES (%s)', (category,))
        conn.commit()
        
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "msg": f"类别 '{category}' 创建成功"}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/delete_category', methods=['POST'])
def delete_category():
    try:
        category = request.form.get('category')
        if not category:
            return jsonify({"status": "error", "msg": "类别名称不能为空"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({"status": "error", "msg": "该类别不存在"}), 400
        
        cursor.execute('DELETE FROM categories WHERE id = %s', (cat['id'],))
        conn.commit()
        
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "msg": f"类别 '{category}' 及其所有场景已删除"}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/data', methods=['GET'])
def get_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, c.name as category_name 
            FROM scenes s 
            JOIN categories c ON s.category_id = c.id 
            ORDER BY c.name, s.scene_name
        ''')
        all_data = cursor.fetchall()
        
        result = []
        for row in all_data:
            row_data = {
                'category': row['category_name'],
                'row': row['id'],
                'data': [
                    {'value': row['id'], 'has_image': False},  # 序号
                    {'value': row['category_name'], 'has_image': False},  # 类别
                    {'value': row['scene_name'], 'has_image': False},  # 场景名称
                    {'value': row['scene_desc'], 'has_image': False},  # 场景说明
                    {'value': row['dataset_link'], 'has_image': False},  # 数据集链接
                    {'value': row['dataset_desc'], 'has_image': False},  # 数据集简介
                    {'value': row['algo_type'], 'has_image': False},  # 算法类型
                    {'value': row['pc_result_img'], 'has_image': row['pc_result_img'] is not None},  # 结果图例
                    {'value': row['pc_accuracy_img'], 'has_image': row['pc_accuracy_img'] is not None},  # 精度信息
                    {'value': row['map_val'], 'has_image': False},  # 模型mAP
                    {'value': row['board_raw_img'], 'has_image': row['board_raw_img'] is not None},  # 板端测试-原图
                    {'value': row['board_pt_img'], 'has_image': row['board_pt_img'] is not None},  # 板端测试-pt推理图
                    {'value': row['board_bin_img'], 'has_image': row['board_bin_img'] is not None},  # 板端测试-单核bin推理图
                    {'value': row['board_perf'], 'has_image': False},  # 板端测试-精度及推理时长
                    {'value': row['board_log_img'], 'has_image': row['board_log_img'] is not None},  # 板端测试-单核bin推理日志
                    {'value': row['bin_location'], 'has_image': False},  # bin文件所在位置
                    {'value': row['remark_text'], 'has_image': row['remark_img'] is not None, 'remark_img': row['remark_img']},  # 备注
                    {'value': row['created_at'].strftime('%Y-%m-%d %H:%M:%S') if row['created_at'] else '', 'has_image': False}  # 提交时间
                ]
            }
            result.append(row_data)
        
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": result, "headers": HEADER_STRUCTURE}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/data/<category>', methods=['GET'])
def get_category_data(category):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({"status": "error", "msg": "类别不存在"}), 400
        
        cursor.execute('''
            SELECT s.*, c.name as category_name 
            FROM scenes s 
            JOIN categories c ON s.category_id = c.id 
            WHERE c.id = %s
            ORDER BY s.scene_name
        ''', (cat['id'],))
        data = cursor.fetchall()
        
        result = []
        for row in data:
            row_data = {
                'row': row['id'],
                'data': [
                    {'value': row['id'], 'has_image': False},
                    {'value': row['category_name'], 'has_image': False},
                    {'value': row['scene_name'], 'has_image': False},
                    {'value': row['scene_desc'], 'has_image': False},
                    {'value': row['dataset_link'], 'has_image': False},
                    {'value': row['dataset_desc'], 'has_image': False},
                    {'value': row['algo_type'], 'has_image': False},
                    {'value': row['pc_result_img'], 'has_image': row['pc_result_img'] is not None},
                    {'value': row['pc_accuracy_img'], 'has_image': row['pc_accuracy_img'] is not None},
                    {'value': row['map_val'], 'has_image': False},
                    {'value': row['board_raw_img'], 'has_image': row['board_raw_img'] is not None},
                    {'value': row['board_pt_img'], 'has_image': row['board_pt_img'] is not None},
                    {'value': row['board_bin_img'], 'has_image': row['board_bin_img'] is not None},
                    {'value': row['board_perf'], 'has_image': False},
                    {'value': row['board_log_img'], 'has_image': row['board_log_img'] is not None},
                    {'value': row['bin_location'], 'has_image': False},
                    {'value': row['remark_text'], 'has_image': row['remark_img'] is not None, 'remark_img': row['remark_img']},
                    {'value': row['created_at'].strftime('%Y-%m-%d %H:%M:%S') if row['created_at'] else '', 'has_image': False}
                ]
            }
            result.append(row_data)
        
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": result, "headers": HEADER_STRUCTURE}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/save', methods=['POST'])
def save_record():
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        category = request.form.get('category')
        scene_name = request.form.get('scene_name')
        scene_desc = request.form.get('scene_desc')
        dataset_link = request.form.get('dataset_link')
        dataset_desc = request.form.get('dataset_desc')
        algo_type = request.form.get('algo_type')
        map_val = request.form.get('map_val')
        board_perf = request.form.get('board_perf')
        bin_location = request.form.get('bin_location')
        remark_text = request.form.get('remark_text')

        pc_result_img = process_image(request.files.get('pc_result_img'))
        pc_accuracy_img = process_image(request.files.get('pc_accuracy_img'))
        board_raw_img = process_image(request.files.get('board_raw_img'))
        board_pt_img = process_image(request.files.get('board_pt_img'))
        board_bin_img = process_image(request.files.get('board_bin_img'))
        board_log_img = process_image(request.files.get('board_log_img'))
        remark_img = process_image(request.files.get('remark_img'))

        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        
        if not cat:
            cursor.execute('INSERT INTO categories (name) VALUES (%s)', (category,))
            conn.commit()
            cat = {'id': cursor.lastrowid}
        
        category_id = cat['id']
        
        cursor.execute('''
            SELECT id FROM scenes WHERE category_id = %s AND scene_name = %s
        ''', (category_id, scene_name))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute('''
                UPDATE scenes SET 
                    scene_desc = %s, dataset_link = %s, dataset_desc = %s, algo_type = %s,
                    pc_result_img = %s, pc_accuracy_img = %s, map_val = %s,
                    board_raw_img = %s, board_pt_img = %s, board_bin_img = %s,
                    board_perf = %s, board_log_img = %s, bin_location = %s,
                    remark_text = %s, remark_img = %s
                WHERE id = %s
            ''', (scene_desc, dataset_link, dataset_desc, algo_type,
                  pc_result_img, pc_accuracy_img, map_val,
                  board_raw_img, board_pt_img, board_bin_img,
                  board_perf, board_log_img, bin_location,
                  remark_text, remark_img, existing['id']))
            action = "更新成功"
        else:
            cursor.execute('''
                INSERT INTO scenes (
                    category_id, scene_name, scene_desc, dataset_link, dataset_desc, algo_type,
                    pc_result_img, pc_accuracy_img, map_val,
                    board_raw_img, board_pt_img, board_bin_img,
                    board_perf, board_log_img, bin_location, remark_text, remark_img
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (category_id, scene_name, scene_desc, dataset_link, dataset_desc, algo_type,
                  pc_result_img, pc_accuracy_img, map_val,
                  board_raw_img, board_pt_img, board_bin_img,
                  board_perf, board_log_img, bin_location, remark_text, remark_img))
            action = "保存成功"
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "msg": f"{action}! 场景: {scene_name}"}), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "msg": f"服务器内部错误: {str(e)}"}), 500

@app.route('/api/delete_scene', methods=['POST'])
def delete_scene():
    try:
        category = request.form.get('category')
        scene_name = request.form.get('scene_name')
        
        if not category or not scene_name:
            return jsonify({"status": "error", "msg": "类别和场景名称不能为空"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({"status": "error", "msg": "类别不存在"}), 400
        
        cursor.execute('DELETE FROM scenes WHERE category_id = %s AND scene_name = %s', (cat['id'], scene_name))
        
        if cursor.rowcount == 0:
            return jsonify({"status": "error", "msg": "场景不存在"}), 400
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "msg": f"场景 '{scene_name}' 已删除"}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/update_field', methods=['POST'])
def update_field():
    try:
        category = request.form.get('category')
        scene_name = request.form.get('scene_name')
        field_name = request.form.get('field_name')
        field_value = request.form.get('field_value', '')
        
        if not category or not scene_name or not field_name:
            return jsonify({"status": "error", "msg": "类别、场景名称和字段名不能为空"}), 400
        
        valid_fields = [
            'scene_desc', 'dataset_link', 'dataset_desc', 'algo_type', 
            'map_val', 'board_perf', 'bin_location', 'remark_text'
        ]
        
        if field_name not in valid_fields:
            return jsonify({"status": "error", "msg": f"不支持的字段: {field_name}"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({"status": "error", "msg": "类别不存在"}), 400
        
        sql = f'UPDATE scenes SET {field_name} = %s WHERE category_id = %s AND scene_name = %s'
        cursor.execute(sql, (field_value, cat['id'], scene_name))
        
        if cursor.rowcount == 0:
            return jsonify({"status": "error", "msg": "场景不存在"}), 400
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "msg": f"字段 '{field_name}' 更新成功"}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/clear_field', methods=['POST'])
def clear_field():
    try:
        category = request.form.get('category')
        scene_name = request.form.get('scene_name')
        field_name = request.form.get('field_name')
        
        if not category or not scene_name or not field_name:
            return jsonify({"status": "error", "msg": "类别、场景名称和字段名不能为空"}), 400
        
        valid_fields = [
            'scene_desc', 'dataset_link', 'dataset_desc', 'algo_type', 
            'map_val', 'board_perf', 'bin_location', 'remark_text',
            'pc_result_img', 'pc_accuracy_img', 'board_raw_img', 
            'board_pt_img', 'board_bin_img', 'board_log_img', 'remark_img'
        ]
        
        if field_name not in valid_fields:
            return jsonify({"status": "error", "msg": f"不支持的字段: {field_name}"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM categories WHERE name = %s', (category,))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({"status": "error", "msg": "类别不存在"}), 400
        
        sql = f'UPDATE scenes SET {field_name} = NULL WHERE category_id = %s AND scene_name = %s'
        cursor.execute(sql, (cat['id'], scene_name))
        
        if cursor.rowcount == 0:
            return jsonify({"status": "error", "msg": "场景不存在"}), 400
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "msg": f"字段 '{field_name}' 已清空"}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_data():
    try:
        keyword = request.args.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({"status": "error", "msg": "搜索关键词不能为空"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, c.name as category_name 
            FROM scenes s 
            JOIN categories c ON s.category_id = c.id 
            WHERE s.scene_name LIKE %s OR s.scene_desc LIKE %s OR 
                  s.dataset_desc LIKE %s OR s.algo_type LIKE %s OR c.name LIKE %s
            ORDER BY c.name, s.scene_name
        ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        
        data = cursor.fetchall()
        
        result = []
        for row in data:
            row_data = {
                'category': row['category_name'],
                'row': row['id'],
                'data': [
                    {'value': row['id'], 'has_image': False},
                    {'value': row['category_name'], 'has_image': False},
                    {'value': row['scene_name'], 'has_image': False},
                    {'value': row['scene_desc'], 'has_image': False},
                    {'value': row['dataset_link'], 'has_image': False},
                    {'value': row['dataset_desc'], 'has_image': False},
                    {'value': row['algo_type'], 'has_image': False},
                    {'value': row['pc_result_img'], 'has_image': row['pc_result_img'] is not None},
                    {'value': row['pc_accuracy_img'], 'has_image': row['pc_accuracy_img'] is not None},
                    {'value': row['map_val'], 'has_image': False},
                    {'value': row['board_raw_img'], 'has_image': row['board_raw_img'] is not None},
                    {'value': row['board_pt_img'], 'has_image': row['board_pt_img'] is not None},
                    {'value': row['board_bin_img'], 'has_image': row['board_bin_img'] is not None},
                    {'value': row['board_perf'], 'has_image': False},
                    {'value': row['board_log_img'], 'has_image': row['board_log_img'] is not None},
                    {'value': row['bin_location'], 'has_image': False},
                    {'value': row['remark_text'], 'has_image': row['remark_img'] is not None, 'remark_img': row['remark_img']},
                    {'value': row['created_at'].strftime('%Y-%m-%d %H:%M:%S') if row['created_at'] else '', 'has_image': False}
                ]
            }
            result.append(row_data)
        
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": result, "headers": HEADER_STRUCTURE}), 200
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    try:
        keyword = request.args.get('keyword', '').strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if keyword:
            cursor.execute('''
                SELECT s.*, c.name as category_name 
                FROM scenes s 
                JOIN categories c ON s.category_id = c.id 
                WHERE s.scene_name LIKE %s OR s.scene_desc LIKE %s OR 
                      s.dataset_desc LIKE %s OR s.algo_type LIKE %s OR c.name LIKE %s
                ORDER BY c.name, s.scene_name
            ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        else:
            cursor.execute('''
                SELECT s.*, c.name as category_name 
                FROM scenes s 
                JOIN categories c ON s.category_id = c.id 
                ORDER BY c.name, s.scene_name
            ''')
        
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        export_data = []
        export_data.append([item['title'] for item in HEADER_STRUCTURE])
        
        for row in data:
            row_data = [
                row['id'],
                row['category_name'],
                row['scene_name'],
                row['scene_desc'] or '',
                row['dataset_link'] or '',
                row['dataset_desc'] or '',
                row['algo_type'] or '',
                '有图片' if row['pc_result_img'] else '',
                '有图片' if row['pc_accuracy_img'] else '',
                row['map_val'] or '',
                '有图片' if row['board_raw_img'] else '',
                '有图片' if row['board_pt_img'] else '',
                '有图片' if row['board_bin_img'] else '',
                row['board_perf'] or '',
                '有图片' if row['board_log_img'] else '',
                row['bin_location'] or '',
                row['remark_text'] or ('有图片' if row['remark_img'] else ''),
                row['created_at'].strftime('%Y-%m-%d %H:%M:%S') if row['created_at'] else ''
            ]
            export_data.append(row_data)
        
        csv_content = '\n'.join([','.join(str(cell).replace(',', '，') for cell in row) for row in export_data])
        
        from flask import Response
        return Response(
            csv_content,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-disposition": f"attachment; filename=export_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"}
        )
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)}), 500

if __name__ == '__main__':
    init_database()
    print(f"服务已启动, 请在浏览器中访问 http://127.0.0.1:5000")
    app.run(debug=True, port=5000)