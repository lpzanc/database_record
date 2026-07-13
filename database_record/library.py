import os
import pandas as pd
import openpyxl
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from datetime import datetime
from PIL import Image as PILImage

app = Flask(__name__)
DATA_FILE = "record.xlsx"
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 定义表头结构
HEADER_STRUCTURE = [
    {"title": "序号", "colspan": 1},
    {"title": "类别", "colspan": 1},
    {"title": "场景名称", "colspan": 1},
    {"title": "场景说明", "colspan": 1},
    {"title": "数据集", "colspan": 2, "children": ["数据集链接", "数据集简介"]},
    {"title": "算法类型", "colspan": 1},
    {"title": "模型验证-PC端测试结果", "colspan": 3, "children": ["结果图例1","结果图例2", "精度信息"]},
    {"title": "模型mAP", "colspan": 1},
    {"title": "模型验证-板端测试结果", "colspan": 5, "children": ["板端测试-原图", "板端测试-pt推理图", "板端测试-单核bin推理图", "板端测试-精度及推理时长", "板端测试-单核bin推理日志"]},
    {"title": "bin文件所在位置", "colspan": 1},
    {"title": "备注", "colspan": 1},
    {"title": "提交时间", "colspan": 1}
]


def get_total_cols():
    return sum(item['colspan'] for item in HEADER_STRUCTURE)

# 初始化表格
def init_excel():
    if not os.path.exists(DATA_FILE):
        wb = Workbook()
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        wb.save(DATA_FILE)
        #ws = wb.active
        #ws.title = "记录表"
        #col_idx = 1
        #for group in HEADER_STRUCTURE:
        #    cell = ws.cell(row=1, column=col_idx, value=group['title'])
        #    cell.font = Font(bold=True)
        #    cell.alignment = Alignment(horizontal='center', vertical='center')
        #    cell.fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
        #    if group['colspan'] > 1:
        #        ws.merge_cells(start_row=1, start_column=col_idx, end_row=1, end_column=col_idx+group["colspan"]-1)
        #        if 'children' in group:
        #            for child in group['children']:
        #                child_cell = ws.cell(row=2, column=col_idx, value=child)
        #                child_cell.font = Font(bold=True)
        #                child_cell.alignment = Alignment(horizontal='center', vertical='center')
        #                child_cell.fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
        #                col_idx += 1
        #    else:
        #        ws.merge_cells(start_row=1, start_column=col_idx, end_row=2, end_column=col_idx)
        #        col_idx += 1
        
        # 设置默认列宽
        for i in range(1, get_total_cols() + 1):
            ws.column_dimensions[get_column_letter(i)].width = 15
        
        # 自动序号
        ws['A3'] = 'IF(B3<>"",ROW()-2,"")'
        for row in range(4, 1001):
            ws[f'A{row}'] = f'=IF(B{row}<>"",ROW()-2,"")'
        
        wb.save(DATA_FILE)

# 图片处理
def process_image(file, max_width=300, max_height=300):
    if not file or file.filename == '':
        return None, None, 0, 0
    filename = secure_filename(file.filename)
    temp_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(temp_path)
    try:
        with PILImage.open(temp_path) as img_pil:
            img_pil.thumbnail((max_width, max_height), PILImage.Resampling.LANCZOS)
            scaled_width_px, scaled_height_px = img_pil.size
            img_pil.save(temp_path)
        img = OpenpyxlImage(temp_path)
        return img, temp_path, scaled_width_px, scaled_height_px
    except Exception as e:
        print(f"图片处理失败: {e}")
        return None, None, 0, 0

@app.route('/')
def index():
    return render_template('record.html')

@app.route('/api/save', methods=['POST'])
def save_record():
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 获取表单数据 
        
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

        #  获取图片文件
        pc_result_img_1 = request.files.get('pc_result_img_1')
        pc_result_img_2 = request.files.get('pc_result_img_2')
        pc_accuracy_img = request.files.get('pc_accuracy_img')
        board_raw_img = request.files.get('board_raw_img')
        board_pt_img = request.files.get('board_pt_img')
        board_bin_img = request.files.get('board_bin_img')
        board_log_img = request.files.get('board_log_img')
        remark_img = request.files.get('remark_img')

        init_excel()
        wb = load_workbook(DATA_FILE, keep_vba=False)
        
        # 工作表处理逻辑
        if category in wb.sheetnames:
            ws = wb[category]
            # 检查列数是否匹配，不匹配重建表头（保留数据）
            if ws.max_column < get_total_cols():
            
                ws.delete_rows(1, 2)
                create_sheet_header(ws)
        else:
            ws = wb.create_sheet(title=category)
            create_sheet_header(ws)

         
        # 现有数据最后行写入新数据
        target_row = ws.max_row + 1
        
        
        is_update = False 

        #  图片处理
        # 清理上次最后输入数据避免残留
        if hasattr(ws, '_images') and isinstance(ws._images, list):
            # 倒序遍历
            for i in range(len(ws._images) - 1, -1, -1):
                try:
                    img = ws._images[i]
                    # Openpyxl 3.x 的锚点属性
                    if hasattr(img.anchor, 'row'):
                        # 如果图片锚点行号等于目标行，则删除
                        if img.anchor.row == target_row:
                            del ws._images[i]
                except Exception as e:
                    print(f"清理图片时出错: {e}")
                    continue

        # 图片预处理
        images_data = {}
        max_row_height_px = 0
        
        
        image_fields = [
            (pc_result_img_1, 'pc_res_1', 'H'), 
            (pc_result_img_2, 'pc_res_2', 'I'), 
            (pc_accuracy_img, 'pc_acc', 'J'),   
            (board_raw_img, 'board_raw', 'M'), 
            (board_pt_img, 'board_pt', 'N'),   
            (board_bin_img, 'board_bin', 'O'), 
            (board_log_img, 'board_log', 'P'), 
            (remark_img, 'remark', 'R')         
        ]

        for img_file, key, col_letter in image_fields:
            img_obj, temp_path, px_w, px_h = process_image(img_file, 300, 300)
            if img_obj:
                images_data[key] = { 
                    'img': img_obj, 
                    'path': temp_path, 
                    'width': px_w, 
                    'height': px_h, 
                    'col': col_letter 
                }
                if px_h > max_row_height_px:
                    max_row_height_px = px_h

        # 数据写入
        # 倒序计算新序号 (每个sheet单独进行)
        current_id = 1
        for r in range(ws.max_row, 1, -1):
            val = ws.cell(row=r, column=1).value
            if isinstance(val, (int, float)) and val >= 1:
                current_id = int(val) + 1
                break

        # 定义样式
        default_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        thin_border = Border(
            left=Side(style='thin'), 
            right=Side(style='thin'), 
            top=Side(style='thin'), 
            bottom=Side(style='thin')
        )
        category_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")

        # 文本数据 
       
        text_data = [
            (1, current_id),                  # A列
            (2, category),                    # B列
            (3, scene_name),                  # C列
            (4, scene_desc),                  # D列
            (5, dataset_link),                # E列
            (6, dataset_desc),                # F列
            (7, algo_type),                   # G列
            # PC端测试的图片列 (H, I, J) 
            (11, map_val),                    # L列
            # 板端测试的图片列 (M, N, O, P) 
            (15, board_perf),                 # Q列
            (17, bin_location),               # R列
            (19, timestamp)                   # T列  
        ]
        
        remark_col = 18 # S列 

        # 写入
        for col_idx, value in text_data:
            cell = ws.cell(row=target_row, column=col_idx, value=value)
            cell.alignment = default_alignment
            cell.border = thin_border

        # 备注：两种输入方式
        remark_cell = ws.cell(row=target_row, column=remark_col)
        if remark_text and 'remark' not in images_data:
            remark_cell.value = remark_text
        else:
            remark_cell.value = "-"
        remark_cell.alignment = default_alignment
        remark_cell.border = thin_border

        
        # 调整行高
        if max_row_height_px > 0:
            ws.row_dimensions[target_row].height = max_row_height_px * 0.8

        # 调整列宽
        for key, data in images_data.items():
            col_letter = data['col']
            
            required_width = data['width'] / 7 #换算像素（需多次试验以找到适合大小）
            if ws.column_dimensions[col_letter].width < required_width:
                ws.column_dimensions[col_letter].width = required_width
            
            # 插入图片
            ws.add_image(data['img'], f"{data['col']}{target_row}")

        wb.save(DATA_FILE)
        
        # 清理临时文件
        for data in images_data.values():
            if data['path'] and os.path.exists(data['path']):
                try:
                    os.remove(data['path'])
                except:
                    pass

        return jsonify({"status": "success", "msg": f"保存成功! 行号: {target_row}"}), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "msg": f"服务器内部错误: {str(e)}"}), 500, 500
#表头设置
def create_sheet_header(ws):
    col_idx = 1
    for group in HEADER_STRUCTURE:
        cell = ws.cell(row=1,column=col_idx,value=group['title'])
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center',vertical='center')
        cell.fill = PatternFill(start_color="F8CBAD",end_color="F8CBAD",fill_type="solid")
        cell.border = Border(
            left=Side(style='thin'), right=Side(style='thin'), 
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        if group['colspan'] > 1:
            # 有子表头，合并第一行的单元格
            ws.merge_cells(start_row=1, start_column=col_idx, end_row=1, end_column=col_idx + group['colspan'] - 1)
            
            if 'children' in group:
                # 遍历写入第二行子表头
                for child in group['children']:
                    child_cell = ws.cell(row=2, column=col_idx, value=child)
                    child_cell.font = Font(bold=True)
                    child_cell.alignment = Alignment(horizontal='center', vertical='center')
                    child_cell.fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
                    child_cell.border = Border(
                        left=Side(style='thin'), right=Side(style='thin'), 
                        top=Side(style='thin'), bottom=Side(style='thin')
                    )
                    col_idx += 1  
        else:
            # 没有子表头，纵向合并一二行
            ws.merge_cells(start_row=1, start_column=col_idx, end_row=2, end_column=col_idx)
            col_idx += 1

    for i in range(1,get_total_cols()+1):
        ws.column_dimensions[get_column_letter(i)].width = 15


if __name__ == '__main__':
    init_excel()
    print(f"服务已启动, 请在浏览器中访问 http://127.0.0.1:5000")
    app.run(debug=True, port=5000)