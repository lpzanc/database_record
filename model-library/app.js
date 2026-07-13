// 应用状态
const appState = {
    currentView: 'list', // 'list' 或 'detail'
    currentCategory: null,
    currentScene: null,
    searchQuery: '',
    filteredData: null
};

// DOM 元素
const elements = {
    modelsView: document.getElementById('modelsView'),
    detailView: document.getElementById('detailView'),
    searchInput: document.getElementById('searchInput'),
    resultCount: document.getElementById('resultCount'),
    backBtn: document.getElementById('backBtn'),
    detailTitle: document.getElementById('detailTitle'),
    sceneDescription: document.getElementById('sceneDescription'),
    datasetContent: document.getElementById('datasetContent'),
    algorithmType: document.getElementById('algorithmType'),
    performanceContent: document.getElementById('performanceContent'),
    resultImage: document.getElementById('resultImage'),
    resultsMetrics: document.getElementById('resultsMetrics'),
    sceneFilters: document.getElementById('sceneFilters')
};

// 初始化
function init() {
    renderCategories();
    setupEventListeners();
    generateSidebarFilters();
}

// 生成侧边栏筛选器
function generateSidebarFilters() {
    // 根据数据动态生成筛选器
    const filterGroups = {};
    
    modelData.categories.forEach(category => {
        category.scenes.forEach(scene => {
            const subtitle = scene.subtitle;
            if (!filterGroups[subtitle]) {
                filterGroups[subtitle] = [];
            }
            filterGroups[subtitle].push({
                id: scene.id,
                title: scene.title,
                category: category.id
            });
        });
    });

    // 渲染筛选器
    let filtersHTML = '';
    Object.entries(filterGroups).forEach(([subtitle, scenes]) => {
        filtersHTML += `
            <div class="filter-group">
                <div class="filter-title">
                    <span>${subtitle}</span>
                    <span class="arrow">▼</span>
                </div>
                <div class="filter-options">
                    ${scenes.map(scene => `
                        <div class="filter-option" data-scene="${scene.id}" data-category="${scene.category}">
                            ${scene.title}
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    });

    elements.sceneFilters.innerHTML = filtersHTML;
}

// 设置事件监听器
function setupEventListeners() {
    // 搜索功能
    elements.searchInput.addEventListener('input', debounce(handleSearch, 300));

    // 返回按钮
    elements.backBtn.addEventListener('click', showListView);

    // 导航切换
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
            item.classList.add('active');
        });
    });

    // 筛选器折叠/展开
    document.addEventListener('click', (e) => {
        if (e.target.closest('.filter-title')) {
            const group = e.target.closest('.filter-group');
            group.classList.toggle('collapsed');
        }

        // 筛选选项点击
        if (e.target.classList.contains('filter-option')) {
            document.querySelectorAll('.filter-option').forEach(o => o.classList.remove('active'));
            e.target.classList.add('active');
            
            const sceneId = e.target.dataset.scene;
            const categoryId = e.target.dataset.category;
            
            if (sceneId) {
                const scene = findSceneById(sceneId);
                if (scene) {
                    showDetailView(scene);
                }
            } else if (categoryId) {
                filterByCategory(categoryId);
            }
        }
    });
}

// 防抖函数
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// 处理搜索
function handleSearch(e) {
    const query = e.target.value.toLowerCase().trim();
    appState.searchQuery = query;

    if (query === '') {
        appState.filteredData = null;
        elements.resultCount.textContent = '';
        renderCategories();
        return;
    }

    // 搜索匹配的场景
    const results = [];
    modelData.categories.forEach(category => {
        category.scenes.forEach(scene => {
            const searchableText = `
                ${scene.title} 
                ${scene.subtitle} 
                ${scene.description} 
                ${scene.algorithm}
                ${category.name}
            `.toLowerCase();

            if (searchableText.includes(query)) {
                results.push({
                    ...scene,
                    categoryName: category.name,
                    categoryIcon: category.icon
                });
            }
        });
    });

    appState.filteredData = results;
    elements.resultCount.textContent = `共找到 ${results.length} 个结果`;
    renderSearchResults(results);
}

// 渲染搜索结果
function renderSearchResults(results) {
    if (results.length === 0) {
        elements.modelsView.innerHTML = `
            <div class="empty-state">
                <p>未找到匹配的模型</p>
            </div>
        `;
        return;
    }

    // 按分类分组
    const grouped = results.reduce((acc, scene) => {
        const key = `${scene.categoryIcon} ${scene.categoryName}`;
        if (!acc[key]) {
            acc[key] = [];
        }
        acc[key].push(scene);
        return acc;
    }, {});

    elements.modelsView.innerHTML = Object.entries(grouped).map(([categoryName, scenes]) => `
        <div class="category-section">
            <div class="category-header">
                <span class="category-title">${categoryName}</span>
            </div>
            <div class="scenes-grid">
                ${scenes.map(scene => `
                    <div class="scene-card" data-scene-id="${scene.id}">
                        <div class="scene-subtitle">${scene.subtitle}</div>
                        <div class="scene-title">【${scene.title}】</div>
                    </div>
                `).join('')}
            </div>
        </div>
    `).join('');

    // 添加点击事件
    document.querySelectorAll('.scene-card').forEach(card => {
        card.addEventListener('click', () => {
            const sceneId = card.dataset.sceneId;
            const scene = findSceneById(sceneId);
            if (scene) {
                showDetailView(scene);
            }
        });
    });
}

// 按分类筛选
function filterByCategory(categoryId) {
    const category = modelData.categories.find(c => c.id === categoryId);
    if (!category) return;

    elements.modelsView.innerHTML = `
        <div class="category-section">
            <div class="category-header">
                <span class="category-icon">${category.icon}</span>
                <span class="category-title">${category.name}</span>
            </div>
            <div class="scenes-grid">
                ${category.scenes.map(scene => `
                    <div class="scene-card" data-scene-id="${scene.id}">
                        <div class="scene-subtitle">${scene.subtitle}</div>
                        <div class="scene-title">【${scene.title}】</div>
                    </div>
                `).join('')}
            </div>
        </div>
    `;

    // 添加点击事件
    document.querySelectorAll('.scene-card').forEach(card => {
        card.addEventListener('click', () => {
            const sceneId = card.dataset.sceneId;
            const scene = findSceneById(sceneId);
            if (scene) {
                showDetailView(scene);
            }
        });
    });
}

// 渲染所有分类
function renderCategories() {
    elements.modelsView.innerHTML = modelData.categories.map(category => `
        <div class="category-section">
            <div class="category-header">
                <span class="category-icon">${category.icon}</span>
                <span class="category-title">${category.name}</span>
            </div>
            <div class="scenes-grid">
                ${category.scenes.map(scene => `
                    <div class="scene-card" data-scene-id="${scene.id}">
                        <div class="scene-subtitle">${scene.subtitle}</div>
                        <div class="scene-title">【${scene.title}】</div>
                    </div>
                `).join('')}
            </div>
        </div>
    `).join('');

    // 添加点击事件
    document.querySelectorAll('.scene-card').forEach(card => {
        card.addEventListener('click', () => {
            const sceneId = card.dataset.sceneId;
            const scene = findSceneById(sceneId);
            if (scene) {
                showDetailView(scene);
            }
        });
    });
}

// 查找场景
function findSceneById(sceneId) {
    for (const category of modelData.categories) {
        const scene = category.scenes.find(s => s.id === sceneId);
        if (scene) {
            return { ...scene, categoryName: category.name };
        }
    }
    return null;
}

// 显示列表视图
function showListView() {
    appState.currentView = 'list';
    elements.detailView.style.display = 'none';
    elements.modelsView.style.display = 'flex';
    
    if (appState.filteredData) {
        renderSearchResults(appState.filteredData);
    } else {
        renderCategories();
    }
}

// 显示详情视图
function showDetailView(scene) {
    appState.currentView = 'detail';
    appState.currentScene = scene;

    elements.modelsView.style.display = 'none';
    elements.detailView.style.display = 'block';

    // 填充详情内容
    elements.detailTitle.textContent = scene.title;
    elements.sceneDescription.textContent = scene.description;
    elements.algorithmType.textContent = scene.algorithm;

    // 渲染数据集信息
    renderDataset(scene.dataset);

    // 渲染性能指标
    renderPerformance(scene.performance);

    // 渲染结果图片和指标
    elements.resultImage.src = scene.imageUrl;
    renderResultsMetrics(scene.results);

    // 滚动到顶部
    window.scrollTo(0, 0);
}

// 渲染数据集信息
function renderDataset(dataset) {
    let html = `
        <div class="dataset-name">${dataset.name}</div>
        <div class="dataset-description">${dataset.description}</div>
    `;

    // 数据集详情
    if (dataset.details) {
        html += `
            <div class="dataset-details">
                <ul>
                    ${dataset.details.map(detail => `<li>${detail}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    // 类别标签
    if (dataset.labels) {
        html += `
            <div class="dataset-labels">
                <div class="dataset-labels-title">类别标签</div>
                <div class="dataset-labels-list">
                    ${dataset.labels.map(label => `<span class="label-tag">${label}</span>`).join('')}
                </div>
            </div>
        `;
    }

    // 标注格式
    if (dataset.format) {
        html += `
            <div class="dataset-format">标注格式：${dataset.format}</div>
        `;
    }

    // 注意事项
    if (dataset.notes) {
        html += `
            <div class="dataset-notes">
                ${dataset.notes.map(note => `<div>${note}</div>`).join('')}
            </div>
        `;
    }

    // 数据集链接
    if (dataset.link) {
        html += `
            <div>
                <span>数据集链接：</span>
                <a href="${dataset.link}" target="_blank" class="dataset-link">${dataset.link}</a>
            </div>
        `;
    }

    elements.datasetContent.innerHTML = html;
}

// 渲染性能指标
function renderPerformance(performance) {
    const items = [
        { label: '置信度范围', value: performance.confidenceRange },
        { label: '推理时长', value: performance.inferenceTime },
        { label: '后处理时长', value: performance.postprocessTime },
        { label: '输入图像大小', value: performance.inputSize },
        { label: 'NPU单/双核', value: performance.npuConfig }
    ];

    if (performance.targetSize) {
        items.push({ label: '目标像素大小', value: performance.targetSize });
    }

    elements.performanceContent.innerHTML = items.map(item => `
        <div class="performance-item">
            <span class="performance-label">${item.label}</span>
            <span class="performance-value">${item.value}</span>
        </div>
    `).join('');
}

// 渲染结果指标
function renderResultsMetrics(results) {
    const metrics = [];
    
    if (results.precision !== undefined) {
        metrics.push({ label: '精确率', value: (results.precision * 100).toFixed(1) + '%' });
    }
    if (results.recall !== undefined) {
        metrics.push({ label: '召回率', value: (results.recall * 100).toFixed(1) + '%' });
    }
    if (results.f1Score !== undefined) {
        metrics.push({ label: 'F1分数', value: (results.f1Score * 100).toFixed(1) + '%' });
    }
    if (results.map50 !== undefined) {
        metrics.push({ label: 'mAP@0.5', value: (results.map50 * 100).toFixed(1) + '%' });
    }
    if (results.map50_95 !== undefined) {
        metrics.push({ label: 'mAP@0.5:0.95', value: (results.map50_95 * 100).toFixed(1) + '%' });
    }
    if (results.iou !== undefined) {
        metrics.push({ label: 'IoU', value: (results.iou * 100).toFixed(1) + '%' });
    }
    if (results.dice !== undefined) {
        metrics.push({ label: 'Dice系数', value: (results.dice * 100).toFixed(1) + '%' });
    }
    if (results.top1Accuracy !== undefined) {
        metrics.push({ label: 'Top-1准确率', value: (results.top1Accuracy * 100).toFixed(1) + '%' });
    }
    if (results.top5Accuracy !== undefined) {
        metrics.push({ label: 'Top-5准确率', value: (results.top5Accuracy * 100).toFixed(1) + '%' });
    }
    if (results.trackingAccuracy !== undefined) {
        metrics.push({ label: '跟踪准确率', value: (results.trackingAccuracy * 100).toFixed(1) + '%' });
    }
    if (results.countingAccuracy !== undefined) {
        metrics.push({ label: '计数准确率', value: (results.countingAccuracy * 100).toFixed(1) + '%' });
    }

    elements.resultsMetrics.innerHTML = metrics.map(metric => `
        <div class="metric-item">
            <div class="metric-label">${metric.label}</div>
            <div class="metric-value">${metric.value}</div>
        </div>
    `).join('');
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', init);
