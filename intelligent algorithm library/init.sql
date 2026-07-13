CREATE DATABASE IF NOT EXISTS data_s DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE data_s;

CREATE TABLE IF NOT EXISTS Categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_records_category ON Records(category);
CREATE INDEX idx_records_scene_name ON Records(scene_name);

INSERT IGNORE INTO Categories (name) VALUES 
('智慧交通与车辆'),
('工业制造与电力'),
('国防与边境安全'),
('智慧城市与公共安全'),
('智慧农业与林业'),
('基建与工程安全'),
('文化遗产与教育娱乐'),
('医疗健康领域');