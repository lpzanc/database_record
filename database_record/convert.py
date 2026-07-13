import openpyxl
from openpyxl.drawing.image import Image
from openpyxl.styles import Border, Side, Alignment, Font, PatternFill
from copy import copy
import openpyxl.utils

def migrate_excel_with_backend_logic(source_file, target_file):
    """
    读取原表内容（含文字和图片）填入新表。
    图片处理完全复刻后端逻辑：等比例缩放（最大宽180px，高150px），并动态调整行高。
    """
    # 1. 加载源工作簿
    wb_source = openpyxl.load_workbook(source_file)
    ws_source = wb_source.active
    
    # 2. 创建新工作簿
    wb_target = openpyxl.Workbook()
    ws_target = wb_target.active
    ws_target.title = "迁移后的数据"

    print("正在迁移文字数据与单元格格式...")
    # 3. 遍历并复制文字内容及样式
    for row in ws_source.iter_rows():
        for cell in row:
            target_cell = ws_target.cell(row=cell.row, column=cell.column, value=cell.value)
            if cell.has_style:
                target_cell.font = copy(cell.font)
                target_cell.border = copy(cell.border)
                target_cell.fill = copy(cell.fill)
                target_cell.number_format = copy(cell.number_format)
                target_cell.protection = copy(cell.protection)
                target_cell.alignment = copy(cell.alignment)
    
    # 复制原表的列宽和行高
    for col in ws_source.column_dimensions:
        ws_target.column_dimensions[col].width = ws_source.column_dimensions[col].width
    for row in ws_source.row_dimensions:
        ws_target.row_dimensions[row].height = ws_source.row_dimensions[row].height

    print("正在提取图片并按后端逻辑处理（等比例缩放+动态行高）...")
    
    # 用于记录每一行需要达到的最大高度（像素）
    row_max_heights = {}

    if hasattr(ws_source, '_images'):
        for img in ws_source._images:
            # 获取图片在原表中的锚点位置
            anchor = img.anchor
            row_idx = anchor._from.row + 1
            col_idx = anchor._from.col + 1
            col_letter = openpyxl.utils.get_column_letter(col_idx)
            
            # --- 修复：兼容不同版本的图片数据提取 ---
            try:
                # 尝试获取图片的二进制数据流（适用于大多数新版本 openpyxl）
                image_bytes = img._data()
            except:
                # 如果 _data() 方法不存在，尝试直接读取 _data 属性
                image_bytes = img._data
            
            # 使用 BytesIO 包装二进制数据，重新创建 Image 对象
            from io import BytesIO
            new_img = Image(BytesIO(image_bytes))
            
            # --- 复刻后端 process_image 的尺寸处理逻辑 ---
           
            max_width, max_height = 200, 200
            original_width, original_height = new_img.width, new_img.height
            
            # 计算缩放比例
            ratio = min(max_width / original_width, max_height / original_height)
            new_width = int(original_width * ratio)
            new_height = int(original_height * ratio)
            
            # 应用缩放后的尺寸
            new_img.width = new_width
            new_img.height = new_height
            
            # 将图片添加到新表的相同位置
            ws_target.add_image(new_img, f"{col_letter}{row_idx}")
            
            # --- 复刻后端行高计算逻辑 ---
            required_height = new_height * 0.8
            
            # 记录该行目前遇到的最大高度要求
            if row_idx not in row_max_heights:
                row_max_heights[row_idx] = required_height
            else:
                row_max_heights[row_idx] = max(row_max_heights[row_idx], required_height)

    # 统一设置所有包含图片的行的行高
    for row_idx, height in row_max_heights.items():
        ws_target.row_dimensions[row_idx].height = height

    # 5. 保存新表格
    wb_target.save(target_file)
    print(f"✅ 迁移完成！新表格已保存为：{target_file}")

# --- 使用示例 ---
if __name__ == "__main__":
    SOURCE_PATH = "tr.xlsx"  # 替换为你的原表路径
    TARGET_PATH = "record.xlsx"  # 替换为你想生成的新表路径
    
    migrate_excel_with_backend_logic(SOURCE_PATH, TARGET_PATH)