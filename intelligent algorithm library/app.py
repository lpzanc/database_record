#后端逻辑-python flask
from flask import Flask,request,render_template,jsonify,send_from_directory
from flask_cors import CORS    #解决跨域问题，若是前后端接口不同
import pymysql
import os
import json
import uuid
from datetime import datetime
import config

app = Flask(__name__)
CORS(app)

#本地测试图片存放目录
BASE_IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'local_test_images')
os.makedirs(BASE_IMAGE_DIR, exist_ok=True)

#图片上传目录
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)




def get_db_connection():
    """连接 MySQL 数据库"""
    try:
        connection = pymysql.connect(
            host=config.DB_CONFIG['host'],
            port=config.DB_CONFIG['port'],
            user=config.DB_CONFIG['user'],
            password=config.DB_CONFIG['password'],
            database=config.DB_CONFIG['database'],
            charset=config.DB_CONFIG['charset'],
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        print(f"数据库连接失败: {e}")
        return None

def save_file_to_system(file, category_name, scene_name):

    if not file:
        return None
        
    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    
    # 构建子目录：uploads/
    safe_category = "".join(c for c in category_name if c not in r'\/:*?"<>|')
    safe_scene = "".join(c for c in scene_name if c not in r'\/:*?"<>|')
    
    scene_path = os.path.join(UPLOAD_FOLDER, safe_category, safe_scene)
    os.makedirs(scene_path, exist_ok=True)
    
    file_path = os.path.join(scene_path, unique_filename)
    file.save(file_path)
    
    # 返回相对路径 (存入数据库)
    rel_path = os.path.join(safe_category, safe_scene, unique_filename).replace("\\", "/")
    return rel_path

@app.route('/')
def index():
    return render_template('replay_view.html')


#获取所有类别，对应前端fetchCategories
@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "数据库连接失败"}), 500
        
    try:
        with conn.cursor() as cursor:
            # 从Categories表中获取所有类别
            cursor.execute("SELECT id, name FROM Categories ORDER BY name")
            rows = cursor.fetchall()
            return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

#新增类别接口
@app.route('/api/categories', methods=['POST'])
def add_category():
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "msg": "数据库连接失败"}), 500
    
    try:
        data = request.get_json()
        category_name = data.get('name', '').strip()
        
        if not category_name:
            return jsonify({"status": "error", "msg": "类别名称不能为空"}), 400
        
        with conn.cursor() as cursor:
            #检查类别是否已存在
            cursor.execute("SELECT id FROM Categories WHERE name=%s", (category_name,))
            existing = cursor.fetchone()
            if existing:
                return jsonify({"status": "error", "msg": "该类别已存在"}), 400
            
            #插入新类别
            cursor.execute("INSERT INTO Categories (name) VALUES (%s)", (category_name,))
            conn.commit()
            
        return jsonify({"status": "success", "msg": "新增类别成功"})
    
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "msg": str(e)}), 500
    finally:
        conn.close()

#保存新数据，对应前端form-add
@app.route('/api/save', methods=['POST'])
def save_record():
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "msg": "数据库连接失败"}), 500
        
    try:
        # 处理表单数据
        category_name = request.form.get('category')
        scene_name = request.form.get('scene_name')
        
        if not category_name or not scene_name:
            return jsonify({"status": "error", "msg": "类别和场景名称是必填项"}), 400

        # 1. 检查类别是否存在，不存在创建
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM Categories WHERE name=%s", (category_name,))
            cat_row = cursor.fetchone()
            if cat_row:
                category_id = cat_row['id']
            else:
                cursor.execute("INSERT INTO Categories (name) VALUES (%s)", (category_name,))
                category_id = conn.insert_id()

        # 2. 处理图片上传
        pc_img1 = save_file_to_system(request.files.get('pc_result_img_1'), category_name, scene_name)
        pc_img2 = save_file_to_system(request.files.get('pc_result_img_2'), category_name, scene_name)
        pc_acc = save_file_to_system(request.files.get('pc_accuracy_img'), category_name, scene_name)
        
        board_raw = save_file_to_system(request.files.get('board_raw_img'), category_name, scene_name)
        board_pt = save_file_to_system(request.files.get('board_pt_img'), category_name, scene_name)
        board_bin = save_file_to_system(request.files.get('board_bin_img'), category_name, scene_name)
        board_log = save_file_to_system(request.files.get('board_log_img'), category_name, scene_name)
        remark_img = save_file_to_system(request.files.get('remark_img'), category_name, scene_name)

        # 3. 插入数据记录
        with conn.cursor() as cursor:
            sql = '''
            INSERT INTO Records (
                category_id, category, scene_name, scene_desc, dataset_link, dataset_desc, algo_type,
                pc_result_img_1, pc_result_img_2, pc_accuracy_img, map_avl,
                board_raw_img, board_pt_img, board_bin_img, board_pref, board_log_img, bin_location,
                remark_text, remark_img
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            '''
            
            cursor.execute(sql, (
                category_id, category_name, scene_name, request.form.get('scene_desc'),
                request.form.get('dataset_link'), request.form.get('dataset_desc'), request.form.get('algo_type'),
                pc_img1, pc_img2, pc_acc, request.form.get('map_avl'),
                board_raw, board_pt, board_bin, request.form.get('board_pref'), board_log, request.form.get('bin_location'),
                request.form.get('remark_text'), remark_img
            ))
            
        conn.commit()
        return jsonify({"status": "success", "msg": "保存成功！"})
        
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "msg": f"保存失败: {str(e)}"}), 500
    finally:
        conn.close()



 #bin文件固定路径
#常量-固定不动
FIXED_BASE_PATH = "/mnt/e283a6ab-be5e-4369-819e-39943d397d66/XTIC/场景库"

@app.route('/submit',methods=['POST'])
def submit():
    # 获取前端传来的选择项

    category = request.form.get('category')      # 类别名称
    scene_idx = request.form.get('sceneIndex')   # 自动生成的序号
    scene_detail = request.form.get('sceneDetail') # 场景名称
    algorithm = request.form.get('algorithm')    # 算法

    # 在后端再次执行拼接逻辑 (确保准确性)
    # 规则：大类文件夹/大类名称-场景x-【场景详细名称】-算法名称
    folder_name = f"{category}-场景{scene_idx}-【{scene_detail}】-{algorithm}"
    final_bin_path = f"{FIXED_BASE_PATH}/{category}/{folder_name}"

    # final_bin_path 即为要找的文件路径

    print(f"系统正在读取 bin 文件所在位置: {final_bin_path}")

    return f"成功！目标路径为: {final_bin_path}" 


#搜索数据，对应删、改中的搜索
@app.route('/api/records', methods=['GET'])
def search_records():

    category_filter = request.args.get('category') 
    
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "数据库连接失败"}), 500
        
    try:
        with conn.cursor() as cursor:
            if category_filter:
                # 模糊匹配类别名称
                cursor.execute('''
                    SELECT * FROM Records 
                    WHERE category LIKE %s
                ''', (f'%{category_filter}%',))
            else:
                cursor.execute('''
                    SELECT * FROM Records 
                    LIMIT 100
                ''')
                
            rows = cursor.fetchall()
            
            
            data = []
            for row in rows:
                
                text_preview = f"链接: {row['dataset_link'] or '无'} | 说明: {row['scene_desc'][:10] or '无'}"
                has_img = bool(row['pc_result_img_1']) # 有任意一张图则说明有图
                
                data.append({
                    "id": row['id'],
                    "scene_name": row['scene_name'],
                    "scene_desc": row['scene_desc'],
                    "dataset_link": row['dataset_link'],
                    "dataset_desc": row['dataset_desc'],
                    "algo_type": row['algo_type'],
                    "pc_result_img_1": row['pc_result_img_1'],
                    "pc_result_img_2": row['pc_result_img_2'],
                    "pc_accuracy_img": row['pc_accuracy_img'],
                    "map_avl": row['map_avl'],
                    "board_raw_img": row['board_raw_img'],
                    "board_pt_img": row['board_pt_img'],
                    "board_bin_img": row['board_bin_img'],
                    "board_pref": row['board_pref'],
                    "board_log_img": row['board_log_img'],
                    "bin_location": row['bin_location'],
                    "remark_text": row['remark_text'],
                    "remark_img": row['remark_img'],
                    "text": text_preview,
                    "has_img": has_img
                })
                
            return jsonify(data)
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

#修改界面
@app.route('/api/record/<int:record_id>', methods=['GET'])
def get_record(record_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "数据库连接失败"}), 500
        
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM Records WHERE id=%s", (record_id,))
            row = cursor.fetchone()
            if not row:
                return jsonify({"error": "未找到记录"}), 404
            return jsonify(row)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

#更新数据，对应前端form-edit提交
@app.route('/api/update', methods=['POST'])
def update_record():
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "msg": "数据库连接失败"}), 500
        
    try:
        record_id = request.form.get('record_id')
        new_category_name = request.form.get('category')
        new_scene_name = request.form.get('scene_name')
        
        if not record_id or not new_category_name or not new_scene_name:
            return jsonify({"status": "error", "msg": "缺少必要参数"}), 400

        #先查找旧数据
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM Records WHERE id=%s", (record_id,))
            old_data = cursor.fetchone()
            if not old_data:
                return jsonify({"status": "error", "msg": "记录不存在"}), 404

        #处理类别，获取类别名，没有则创建
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM Categories WHERE name=%s", (new_category_name,))
            cat_row = cursor.fetchone()
            if cat_row:
                final_category_id = cat_row['id']
            else:
                cursor.execute("INSERT INTO Categories (name) VALUES (%s)", (new_category_name,))
                final_category_id = conn.insert_id()

        #处理所有图片字段

        image_fields = [
            'pc_result_img_1', 'pc_result_img_2', 'pc_accuracy_img',
            'board_raw_img', 'board_pt_img', 'board_bin_img', 
            'board_log_img', 'remark_img'
        ]
        
        #存放最终要更新到数据库里的图片路径
        final_images = {}
        
        for field in image_fields:
            #从前端请求中获取新上传的文件
            new_file = request.files.get(field)
            
            #如果前端传了新文件，且文件名不为空，保存新文件并更新路径
            if new_file and new_file.filename:
                final_images[field] = save_file_to_system(new_file, new_category_name, new_scene_name)
            else:
                # 如果前端没传新文件，就从旧数据(old_data)里把原来的路径拿出来，保持原样
                final_images[field] = old_data.get(field)

        #完整更新数据库
        with conn.cursor() as cursor:
            sql = '''
            UPDATE Records SET 
                category_id=%s, category=%s, scene_name=%s, 
                scene_desc=%s, dataset_link=%s, dataset_desc=%s, algo_type=%s,
                pc_result_img_1=%s, pc_result_img_2=%s, pc_accuracy_img=%s, map_avl=%s,
                board_raw_img=%s, board_pt_img=%s, board_bin_img=%s, 
                board_pref=%s, board_log_img=%s, bin_location=%s,
                remark_text=%s, remark_img=%s
            WHERE id=%s
            '''
            
            cursor.execute(sql, (
                final_category_id, new_category_name, new_scene_name,
                request.form.get('scene_desc'), request.form.get('dataset_link'), 
                request.form.get('dataset_desc'), request.form.get('algo_type'),
                final_images['pc_result_img_1'], final_images['pc_result_img_2'], 
                final_images['pc_accuracy_img'], request.form.get('map_avl'),
                final_images['board_raw_img'], final_images['board_pt_img'], 
                final_images['board_bin_img'], request.form.get('board_pref'), 
                final_images['board_log_img'], request.form.get('bin_location'),
                request.form.get('remark_text'), final_images['remark_img'],
                record_id
            ))
            
        conn.commit()
        return jsonify({"status": "success", "msg": "更新成功！"})
        
    except Exception as e:
        conn.rollback()
        print(f"更新报错: {e}") 
        return jsonify({"status": "error", "msg": str(e)}), 500
    finally:
        conn.close()

#删除接口
@app.route('/api/delete', methods=['POST'])
def delete_records():
    data = request.get_json()
    ids = data.get('ids', [])
    
    if not ids:
        return jsonify({"status": "error", "msg": "没有选择要删除的记录"}), 400
        
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "msg": "数据库连接失败"}), 500
        
    try:
        with conn.cursor() as cursor:
            # 获取删除图片路径
            placeholders = ','.join(['%s'] * len(ids))
            cursor.execute(f"SELECT * FROM Records WHERE id IN ({placeholders})", ids)
            rows = cursor.fetchall()
            
            #物理删除图片 (最好不用)
            for row in rows:
                image_fields = [
                    'pc_result_img_1', 'pc_result_img_2', 'pc_accuracy_img',
                    'board_raw_img', 'board_pt_img', 'board_bin_img', 'board_log_img',
                    'remark_img'
                ]
                for field in image_fields:
                    img_path = row.get(field)
                    if img_path:

                        full_file_path = os.path.join(UPLOAD_FOLDER, img_path)
                        if os.path.exists(full_file_path):
                            os.remove(full_file_path)
                            print(f"已删除文件: {full_file_path}")
            
            # 删除数据库记录
            cursor.execute(f"DELETE FROM Records WHERE id IN ({placeholders})", ids)
            conn.commit()
            return jsonify({"status": "success", "msg": f"成功删除 {len(ids)} 条记录"})
            
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "msg": str(e)}), 500
    finally:
        conn.close()


#关键字搜索接口
@app.route('/api/search-keyword', methods=['GET'])
def search_records_keyword():
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify([]) # 无关键字，返回空
        
    conn = get_db_connection()
    if not conn: return jsonify({"error": "数据库连接失败"}), 500
    
    try:
        with conn.cursor() as cursor:
            #模糊搜索，添加category字段支持
            search_pattern = f'%{keyword}%'
            sql = '''
            SELECT * FROM Records 
            WHERE category LIKE %s 
               OR scene_name LIKE %s 
               OR scene_desc LIKE %s 
               OR algo_type LIKE %s 
               OR remark_text LIKE %s
               OR dataset_link LIKE %s
            '''
            cursor.execute(sql, (search_pattern, search_pattern, search_pattern, search_pattern, search_pattern, search_pattern))
            rows = cursor.fetchall()
            return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()     

@app.route('/files/<path:filename>')
def custom_static(filename):
    # 前端展示图片时，src 应该是 /files/相对路径
    return send_from_directory(UPLOAD_FOLDER, filename)

# --- 主程序入口 ---
if __name__ == '__main__':
    print("服务器运行中... 访问 http://localhost:8080")
    app.run(host='0.0.0.0', port=8080, debug=True)









