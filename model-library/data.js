const modelData = {
  categories: [
    {
      id: 'industry',
      name: '工业',
      icon: '🏭',
      scenes: [
        {
          id: 'industry-1',
          title: '工地施工安全检测',
          subtitle: '正常拍摄',
          description: '应用于建筑工地场景，可识别安全帽佩戴、危险区域闯入、人员聚集等安全违规行为，实时监测工地安全状况。',
          dataset: {
            name: 'Construction Safety Dataset',
            description: '包含 50,000+ 张建筑工地图像，涵盖安全帽检测、危险区域识别、人员行为分析等场景。数据采集自全国 30+ 个建筑工地，涵盖不同天气和光照条件。',
            labels: ['安全帽', '反光衣', '危险区域', '人员', '机械设备'],
            format: '<x_center>, <y_center>, <width>, <height>, <class_id>',
            link: 'https://github.com/construction-safety/dataset'
          },
          algorithm: 'YOLOv8 - 目标检测',
          performance: {
            confidenceRange: '0.312-0.945',
            inferenceTime: '22.156 ms',
            postprocessTime: '5.234 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.923,
            recall: 0.891,
            f1Score: 0.907,
            map50: 0.934,
            map50_95: 0.856
          },
          imageUrl: 'https://via.placeholder.com/400x300/4a90d9/ffffff?text=工地安全检测'
        },
        {
          id: 'industry-2',
          title: '建筑物裂缝检测',
          subtitle: '正常拍摄',
          description: '应用于建筑物外观检测，可自动识别墙体裂缝、结构损伤等建筑缺陷，辅助建筑安全评估。',
          dataset: {
            name: 'Building Crack Dataset',
            description: '包含 15,000+ 张建筑物图像，标注了各类裂缝、损伤区域。数据来源于城市建筑巡检，涵盖住宅、商业建筑等多种类型。',
            labels: ['横向裂缝', '纵向裂缝', '网状裂缝', '结构性损伤'],
            format: '<segmentation_mask>, <class_id>',
            link: 'https://github.com/building-crack/dataset'
          },
          algorithm: 'U-Net + ResNet50 - 语义分割',
          performance: {
            confidenceRange: '0.456-0.987',
            inferenceTime: '35.789 ms',
            postprocessTime: '8.123 ms',
            inputSize: '512*512',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.891,
            recall: 0.867,
            f1Score: 0.879,
            iou: 0.823,
            dice: 0.901
          },
          imageUrl: 'https://via.placeholder.com/400x300/e74c3c/ffffff?text=裂缝检测'
        },
        {
          id: 'industry-3',
          title: '地下煤矿生产安全监管',
          subtitle: '正常拍摄',
          description: '应用于地下煤矿环境，可识别人员定位、设备状态、瓦斯检测等安全指标，保障煤矿生产安全。',
          dataset: {
            name: 'Mine Safety Dataset',
            description: '包含 80,000+ 张煤矿井下图像，涵盖人员检测、设备监控、环境安全等多个维度。数据来自 10+ 个大型煤矿。',
            labels: ['人员', '矿车', '支护设备', '通风设备', '积水区域'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <confidence>',
            link: 'https://github.com/mine-safety/dataset'
          },
          algorithm: 'YOLOv5 + DeepSORT - 目标检测与跟踪',
          performance: {
            confidenceRange: '0.289-0.923',
            inferenceTime: '28.364 ms',
            postprocessTime: '6.956 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.912,
            recall: 0.889,
            f1Score: 0.900,
            map50: 0.928,
            trackingAccuracy: 0.945
          },
          imageUrl: 'https://via.placeholder.com/400x300/34495e/ffffff?text=煤矿安全检测'
        }
      ]
    },
    {
      id: 'traffic',
      name: '智慧交通',
      icon: '🚗',
      scenes: [
        {
          id: 'traffic-1',
          title: '交通类全场景',
          subtitle: '无人机航拍',
          description: '应用于无人机航拍交通类场景，可识别10类交通工具：行人、路人、自行车、汽车、货车、卡车、三轮车、敞篷三轮车、公交车、摩托车。',
          dataset: {
            name: 'VisDrone2019',
            description: 'VisDrone2019 是由天津大学机器学习与数据挖掘实验室 AISKYEYE 团队采集并标注的大规模无人机视觉基准数据集，旨在推动无人机图像与视频分析的计算机视觉研究。数据来源于 14 个中国城市，涵盖城市与农村、多种天气与光照条件，使用不同型号无人机平台拍摄。',
            details: [
              '数据集包含 288 段视频（261,908 帧）与 10,209 张静态图像',
              '标注了 260 万+ 个目标框',
              '类别覆盖行人、车辆、自行车、三轮车等',
              '附带可见性、遮挡程度、截断比例等属性信息'
            ],
            labels: [
              '0 忽略区域',
              '1 pedestrian',
              '2 people',
              '3 bicycle',
              '4 car',
              '5 van',
              '6 truck',
              '7 tricycle',
              '8 awning-tricycle',
              '9 bus',
              '10 motor',
              '11 others',
              
            ],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <object_category>, <truncation>, <occlusion>',
            notes: [
              '* truncation: 0 无截断，1 部分截断（1%-50%）',
              '* occlusion: 0 无遮挡，1部分遮挡（1%-50%），2重度遮挡（50%-100%）'
             
            ],
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.256-0.863',
            inferenceTime: '28.364 ms',
            postprocessTime: '6.956 ms',
            inputSize: '640*640',
            targetSize: '-',
            npuConfig: 'FP16-单核'
          },
          results:{
            precision: 0.887,
            recall:0.856
          }
          results: {
            precision: 0.887,
            recall: 0.856,
            f1Score: 0.871,
            map50: 0.912,
            map50_95: 0.789
          },
          imageUrl: 'https://via.placeholder.com/400x300/3498db/ffffff?text=交通全场景检测'
        },
        {
          id: 'traffic-2',
          title: '自行车检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的自行车目标检测，优化小目标检测性能。',
          dataset: {
            name: 'VisDrone2019-Bicycle',
            description: '从 VisDrone2019 数据集中提取的自行车专用数据集，包含 15,000+ 自行车目标标注。',
            labels: ['bicycle'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.312-0.891',
            inferenceTime: '25.123 ms',
            postprocessTime: '5.678 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.856,
            recall: 0.834,
            f1Score: 0.845,
            map50: 0.889
          },
          imageUrl: 'https://via.placeholder.com/400x300/2ecc71/ffffff?text=自行车检测'
        },
        {
          id: 'traffic-3',
          title: '行人检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的行人目标检测，支持密集人群场景。',
          dataset: {
            name: 'VisDrone2019-Pedestrian',
            description: '从 VisDrone2019 数据集中提取的行人专用数据集，包含 80,000+ 行人目标标注。',
            labels: ['pedestrian', 'people'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S + CBAM - 目标检测',
          performance: {
            confidenceRange: '0.298-0.912',
            inferenceTime: '26.789 ms',
            postprocessTime: '6.234 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.878,
            recall: 0.845,
            f1Score: 0.861,
            map50: 0.901
          },
          imageUrl: 'https://via.placeholder.com/400x300/9b59b6/ffffff?text=行人检测'
        },
        {
          id: 'traffic-4',
          title: '三轮车检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的三轮车目标检测。',
          dataset: {
            name: 'VisDrone2019-Tricycle',
            description: '从 VisDrone2019 数据集中提取的三轮车专用数据集，包含 12,000+ 三轮车目标标注。',
            labels: ['tricycle', 'awning-tricycle'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.334-0.878',
            inferenceTime: '24.567 ms',
            postprocessTime: '5.456 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.834,
            recall: 0.812,
            f1Score: 0.823,
            map50: 0.867
          },
          imageUrl: 'https://via.placeholder.com/400x300/f39c12/ffffff?text=三轮车检测'
        },
        {
          id: 'traffic-5',
          title: '摩托车检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的摩托车目标检测。',
          dataset: {
            name: 'VisDrone2019-Motor',
            description: '从 VisDrone2019 数据集中提取的摩托车专用数据集，包含 18,000+ 摩托车目标标注。',
            labels: ['motor'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.345-0.889',
            inferenceTime: '24.234 ms',
            postprocessTime: '5.345 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.845,
            recall: 0.823,
            f1Score: 0.834,
            map50: 0.878
          },
          imageUrl: 'https://via.placeholder.com/400x300/e67e22/ffffff?text=摩托车检测'
        },
        {
          id: 'traffic-6',
          title: '汽车检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的汽车目标检测。',
          dataset: {
            name: 'VisDrone2019-Car',
            description: '从 VisDrone2019 数据集中提取的汽车专用数据集，包含 150,000+ 汽车目标标注。',
            labels: ['car', 'van', 'truck', 'bus'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.267-0.934',
            inferenceTime: '27.123 ms',
            postprocessTime: '6.123 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.901,
            recall: 0.878,
            f1Score: 0.889,
            map50: 0.923
          },
          imageUrl: 'https://via.placeholder.com/400x300/1abc9c/ffffff?text=汽车检测'
        },
        {
          id: 'traffic-7',
          title: '火车检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的火车目标检测。',
          dataset: {
            name: 'VisDrone2019-Train',
            description: '从 VisDrone2019 数据集中提取的火车专用数据集，包含 5,000+ 火车目标标注。',
            labels: ['train'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.412-0.956',
            inferenceTime: '23.456 ms',
            postprocessTime: '5.234 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.923,
            recall: 0.901,
            f1Score: 0.912,
            map50: 0.945
          },
          imageUrl: 'https://via.placeholder.com/400x300/34495e/ffffff?text=火车检测'
        },
        {
          id: 'traffic-8',
          title: '直升机检测',
          subtitle: '无人机航拍',
          description: '专门针对无人航拍场景中的直升机目标检测。',
          dataset: {
            name: 'VisDrone2019-Helicopter',
            description: '从 VisDrone2019 数据集中提取的直升机专用数据集，包含 2,000+ 直升机目标标注。',
            labels: ['helicopter'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <confidence>',
            link: 'https://github.com/VisDrone/VisDrone-Dataset'
          },
          algorithm: 'YOLOv5-S - 目标检测',
          performance: {
            confidenceRange: '0.445-0.978',
            inferenceTime: '23.123 ms',
            postprocessTime: '5.123 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.934,
            recall: 0.912,
            f1Score: 0.923,
            map50: 0.956
          },
          imageUrl: 'https://via.placeholder.com/400x300/16a085/ffffff?text=直升机检测'
        },
        {
          id: 'traffic-9',
          title: '无人驾驶环境感知',
          subtitle: '红外热成像',
          description: '应用于无人驾驶场景的红外热成像目标检测，支持夜间和低能见度环境。',
          dataset: {
            name: 'FLIR Thermal Dataset',
            description: '包含 14,000+ 张红外热成像图像，涵盖行人、车辆、自行车等目标。数据包含白天和夜间场景，支持全天候感知。',
            labels: ['person', 'car', 'bicycle', 'dog'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://www.flir.com/oem/adas/thermal-dataset/'
          },
          algorithm: 'YOLOv5-S + 注意力机制 - 目标检测',
          performance: {
            confidenceRange: '0.289-0.912',
            inferenceTime: '29.567 ms',
            postprocessTime: '7.234 ms',
            inputSize: '640*512',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.867,
            recall: 0.845,
            f1Score: 0.856,
            map50: 0.889
          },
          imageUrl: 'https://via.placeholder.com/400x300/c0392b/ffffff?text=红外热成像检测'
        }
      ]
    },
    {
      id: 'firefighting',
      name: '消防',
      icon: '🚒',
      scenes: [
        {
          id: 'fire-1',
          title: '火灾检测',
          subtitle: '可见光/红外',
          description: '应用于火灾早期预警，可识别烟雾、明火等火灾特征，支持室内和室外场景。',
          dataset: {
            name: 'Fire Detection Dataset',
            description: '包含 25,000+ 张火灾相关图像，涵盖烟雾、明火等不同阶段。数据来自真实火灾场景和模拟实验。',
            labels: ['smoke', 'fire', 'intense_fire'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/fire-detection/dataset'
          },
          algorithm: 'YOLOv8 + 时序分析 - 目标检测',
          performance: {
            confidenceRange: '0.345-0.987',
            inferenceTime: '24.567 ms',
            postprocessTime: '5.789 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.912,
            recall: 0.889,
            f1Score: 0.900,
            map50: 0.934
          },
          imageUrl: 'https://via.placeholder.com/400x300/e74c3c/ffffff?text=火灾检测'
        },
        {
          id: 'fire-2',
          title: '消防通道占用检测',
          subtitle: '正常拍摄',
          description: '应用于消防通道监控，可识别通道占用、堵塞等违规行为，保障消防安全通道畅通。',
          dataset: {
            name: 'Fire Lane Dataset',
            description: '包含 20,000+ 张消防通道图像，标注了车辆占用、杂物堆放等违规行为。',
            labels: ['vehicle', 'obstacle', 'person'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/fire-lane/dataset'
          },
          algorithm: 'YOLOv8 - 目标检测',
          performance: {
            confidenceRange: '0.312-0.945',
            inferenceTime: '23.456 ms',
            postprocessTime: '5.456 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.889,
            recall: 0.867,
            f1Score: 0.878,
            map50: 0.912
          },
          imageUrl: 'https://via.placeholder.com/400x300/f39c12/ffffff?text=消防通道检测'
        }
      ]
    },
    {
      id: 'marine',
      name: '海洋',
      icon: '🌊',
      scenes: [
        {
          id: 'marine-1',
          title: '船舶检测',
          subtitle: '卫星/无人机',
          description: '应用于海洋监控，可识别各类船舶目标，支持海上交通管理和安全监控。',
          dataset: {
            name: 'Ship Detection Dataset',
            description: '包含 40,000+ 张海洋图像，涵盖货船、渔船、军舰等多种船舶类型。数据来源包括卫星图像和无人机航拍。',
            labels: ['cargo_ship', 'fishing_boat', 'passenger_ship', 'warship', 'sailboat'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/ship-detection/dataset'
          },
          algorithm: 'YOLOv8 + SAR增强 - 目标检测',
          performance: {
            confidenceRange: '0.289-0.956',
            inferenceTime: '31.234 ms',
            postprocessTime: '7.123 ms',
            inputSize: '800*800',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.901,
            recall: 0.878,
            f1Score: 0.889,
            map50: 0.923
          },
          imageUrl: 'https://via.placeholder.com/400x300/3498db/ffffff?text=船舶检测'
        },
        {
          id: 'marine-2',
          title: '海洋垃圾检测',
          subtitle: '无人机航拍',
          description: '应用于海洋环境监测，可识别海面和海滩垃圾，辅助海洋环境保护。',
          dataset: {
            name: 'Marine Debris Dataset',
            description: '包含 15,000+ 张海洋垃圾图像，涵盖塑料、木材、金属等不同类型的海洋垃圾。',
            labels: ['plastic', 'wood', 'metal', 'organic', 'unknown'],
            format: '<segmentation_mask>, <class_id>',
            link: 'https://github.com/marine-debris/dataset'
          },
          algorithm: 'Mask R-CNN - 实例分割',
          performance: {
            confidenceRange: '0.356-0.923',
            inferenceTime: '45.678 ms',
            postprocessTime: '10.234 ms',
            inputSize: '512*512',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.867,
            recall: 0.845,
            f1Score: 0.856,
            map50: 0.889
          },
          imageUrl: 'https://via.placeholder.com/400x300/1abc9c/ffffff?text=海洋垃圾检测'
        }
      ]
    },
    {
      id: 'agriculture',
      name: '农牧业',
      icon: '🌾',
      scenes: [
        {
          id: 'agri-1',
          title: '农作物病虫害检测',
          subtitle: '正常拍摄',
          description: '应用于农业生产，可识别作物病虫害类型和程度，辅助精准农业管理。',
          dataset: {
            name: 'Plant Disease Dataset',
            description: '包含 50,000+ 张农作物图像，涵盖 30+ 种常见病虫害。数据来自田间实拍，包含不同生长阶段。',
            labels: ['healthy', 'leaf_blight', 'powdery_mildew', 'rust', 'bacterial_spot'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <severity>',
            link: 'https://github.com/plant-disease/dataset'
          },
          algorithm: 'EfficientNet-B4 - 图像分类',
          performance: {
            confidenceRange: '0.412-0.978',
            inferenceTime: '18.234 ms',
            postprocessTime: '3.456 ms',
            inputSize: '380*380',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.934,
            recall: 0.912,
            f1Score: 0.923,
            top1Accuracy: 0.945,
            top5Accuracy: 0.987
          },
          imageUrl: 'https://via.placeholder.com/400x300/27ae60/ffffff?text=病虫害检测'
        },
        {
          id: 'agri-2',
          title: '牲畜计数与行为分析',
          subtitle: '无人机航拍',
          description: '应用于牧场管理，可自动统计牲畜数量并分析行为模式。',
          dataset: {
            name: 'Livestock Dataset',
            description: '包含 30,000+ 张牧场图像，涵盖牛、羊、猪等常见牲畜。数据来自无人机航拍，支持密集场景。',
            labels: ['cow', 'sheep', 'pig', 'horse'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/livestock/dataset'
          },
          algorithm: 'YOLOv8 + 密度估计 - 目标检测',
          performance: {
            confidenceRange: '0.334-0.945',
            inferenceTime: '26.789 ms',
            postprocessTime: '6.234 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.889,
            recall: 0.867,
            f1Score: 0.878,
            map50: 0.912,
            countingAccuracy: 0.956
          },
          imageUrl: 'https://via.placeholder.com/400x300/f39c12/ffffff?text=牲畜检测'
        }
      ]
    },
    {
      id: 'defense',
      name: '国防军事',
      icon: '🛡️',
      scenes: [
        {
          id: 'defense-1',
          title: '军事目标识别',
          subtitle: '卫星/无人机',
          description: '应用于军事侦察，可识别坦克、装甲车、飞机等军事目标。',
          dataset: {
            name: 'Military Target Dataset',
            description: '包含 35,000+ 张军事目标图像，涵盖坦克、装甲车、飞机、舰船等多种目标类型。',
            labels: ['tank', 'armored_vehicle', 'aircraft', 'ship', 'artillery'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/military-target/dataset'
          },
          algorithm: 'YOLOv8 + 超分辨率 - 目标检测',
          performance: {
            confidenceRange: '0.378-0.967',
            inferenceTime: '32.456 ms',
            postprocessTime: '7.567 ms',
            inputSize: '800*800',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.912,
            recall: 0.889,
            f1Score: 0.900,
            map50: 0.934
          },
          imageUrl: 'https://via.placeholder.com/400x300/34495e/ffffff?text=军事目标识别'
        },
        {
          id: 'defense-2',
          title: '边境监控',
          subtitle: '热成像/可见光',
          description: '应用于边境安全监控，可识别人员、车辆越境行为。',
          dataset: {
            name: 'Border Surveillance Dataset',
            description: '包含 45,000+ 张边境监控图像，涵盖白天、夜间、恶劣天气等多种场景。',
            labels: ['person', 'vehicle', 'group', 'animal'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <behavior>',
            link: 'https://github.com/border-surveillance/dataset'
          },
          algorithm: 'YOLOv8 + 行为分析 - 目标检测与跟踪',
          performance: {
            confidenceRange: '0.312-0.934',
            inferenceTime: '29.123 ms',
            postprocessTime: '6.789 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.889,
            recall: 0.867,
            f1Score: 0.878,
            map50: 0.912
          },
          imageUrl: 'https://via.placeholder.com/400x300/2c3e50/ffffff?text=边境监控'
        }
      ]
    },
    {
      id: 'city',
      name: '市容整治',
      icon: '🏙️',
      scenes: [
        {
          id: 'city-1',
          title: '违章建筑检测',
          subtitle: '卫星/无人机',
          description: '应用于城市规划管理，可识别违章建筑、违规占地等行为。',
          dataset: {
            name: 'Illegal Construction Dataset',
            description: '包含 25,000+ 张城市建筑图像，标注了违章建筑、违规占地等区域。',
            labels: ['illegal_building', 'illegal_land_use', 'construction_site'],
            format: '<segmentation_mask>, <class_id>',
            link: 'https://github.com/illegal-construction/dataset'
          },
          algorithm: 'U-Net + 变化检测 - 语义分割',
          performance: {
            confidenceRange: '0.423-0.956',
            inferenceTime: '38.567 ms',
            postprocessTime: '8.234 ms',
            inputSize: '512*512',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.901,
            recall: 0.878,
            f1Score: 0.889,
            iou: 0.834,
            dice: 0.909
          },
          imageUrl: 'https://via.placeholder.com/400x300/95a5a6/ffffff?text=违章建筑检测'
        },
        {
          id: 'city-2',
          title: '占道经营检测',
          subtitle: '正常拍摄',
          description: '应用于市容管理，可识别占道经营、乱摆摊等违规行为。',
          dataset: {
            name: 'Street Vendor Dataset',
            description: '包含 20,000+ 张街道图像，标注了占道经营、乱摆摊等违规行为。',
            labels: ['street_vendor', 'illegal_parking', 'obstruction'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>',
            link: 'https://github.com/street-vendor/dataset'
          },
          algorithm: 'YOLOv8 - 目标检测',
          performance: {
            confidenceRange: '0.356-0.923',
            inferenceTime: '25.678 ms',
            postprocessTime: '5.789 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.878,
            recall: 0.856,
            f1Score: 0.867,
            map50: 0.901
          },
          imageUrl: 'https://via.placeholder.com/400x300/e67e22/ffffff?text=占道经营检测'
        }
      ]
    },
    {
      id: 'power',
      name: '电力',
      icon: '⚡',
      scenes: [
        {
          id: 'power-1',
          title: '输电线路巡检',
          subtitle: '无人机航拍',
          description: '应用于电力设施巡检，可识别绝缘子破损、导线断股等缺陷。',
          dataset: {
            name: 'Power Line Inspection Dataset',
            description: '包含 40,000+ 张输电线路图像，涵盖绝缘子、导线、杆塔等设备的各类缺陷。',
            labels: ['insulator_damage', 'conductor_broken', 'tower_corrosion', 'foreign_object'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <severity>',
            link: 'https://github.com/power-line/dataset'
          },
          algorithm: 'YOLOv8 + 细粒度分类 - 目标检测',
          performance: {
            confidenceRange: '0.389-0.978',
            inferenceTime: '27.456 ms',
            postprocessTime: '6.234 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.923,
            recall: 0.901,
            f1Score: 0.912,
            map50: 0.945
          },
          imageUrl: 'https://via.placeholder.com/400x300/f1c40f/ffffff?text=输电线路巡检'
        },
        {
          id: 'power-2',
          title: '变电站设备监测',
          subtitle: '正常拍摄/红外',
          description: '应用于变电站设备监控，可识别设备异常发热、漏油等问题。',
          dataset: {
            name: 'Substation Equipment Dataset',
            description: '包含 30,000+ 张变电站设备图像，包括可见光和红外图像，标注了设备异常状态。',
            labels: ['normal', 'overheating', 'oil_leak', 'corona_discharge'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <temperature>',
            link: 'https://github.com/substation/dataset'
          },
          algorithm: 'YOLOv8 + 温度分析 - 目标检测',
          performance: {
            confidenceRange: '0.412-0.967',
            inferenceTime: '28.789 ms',
            postprocessTime: '6.567 ms',
            inputSize: '640*512',
            npuConfig: 'FP16-双核'
          },
          results: {
            precision: 0.912,
            recall: 0.889,
            f1Score: 0.900,
            map50: 0.934
          },
          imageUrl: 'https://via.placeholder.com/400x300/e74c3c/ffffff?text=变电站监测'
        }
      ]
    },
    {
      id: 'manufacturing',
      name: '制造业',
      icon: '⚙️',
      scenes: [
        {
          id: 'manu-1',
          title: '产品缺陷检测',
          subtitle: '工业相机',
          description: '应用于生产线质量检测，可识别产品表面缺陷、尺寸偏差等问题。',
          dataset: {
            name: 'Product Defect Dataset',
            description: '包含 60,000+ 张工业产品图像，涵盖划痕、凹陷、污渍、变形等各类缺陷。',
            labels: ['scratch', 'dent', 'stain', 'deformation', 'missing_part'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <defect_size>',
            link: 'https://github.com/product-defect/dataset'
          },
          algorithm: 'YOLOv8 + 异常检测 - 目标检测',
          performance: {
            confidenceRange: '0.445-0.989',
            inferenceTime: '21.234 ms',
            postprocessTime: '4.567 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.945,
            recall: 0.923,
            f1Score: 0.934,
            map50: 0.967
          },
          imageUrl: 'https://via.placeholder.com/400x300/3498db/ffffff?text=缺陷检测'
        },
        {
          id: 'manu-2',
          title: '零部件装配检测',
          subtitle: '工业相机',
          description: '应用于装配线质量检测，可识别零部件缺失、装配错误等问题。',
          dataset: {
            name: 'Assembly Inspection Dataset',
            description: '包含 35,000+ 张装配图像，标注了零部件位置、装配状态等信息。',
            labels: ['correct_assembly', 'missing_part', 'wrong_position', 'loose_connection'],
            format: '<bbox_left>, <bbox_top>, <bbox_width>, <bbox_height>, <class_id>, <position_accuracy>',
            link: 'https://github.com/assembly-inspection/dataset'
          },
          algorithm: 'YOLOv8 + 关键点检测 - 目标检测',
          performance: {
            confidenceRange: '0.423-0.978',
            inferenceTime: '22.567 ms',
            postprocessTime: '4.789 ms',
            inputSize: '640*640',
            npuConfig: 'FP16-单核'
          },
          results: {
            precision: 0.934,
            recall: 0.912,
            f1Score: 0.923,
            map50: 0.956
          },
          imageUrl: 'https://via.placeholder.com/400x300/2ecc71/ffffff?text=装配检测'
        }
      ]
    }
  ]
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = modelData;
}
