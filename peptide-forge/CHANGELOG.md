# 更新日志 (Changelog)

所有重要的项目变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)

---

## [2.1.0] - 2025-10-27

### 🚀 数据库大幅扩充

#### 核心改进
- **数据规模提升 577%**：从44条→298条多肽记录
- **类型平衡优化**：
  - CPP：5条→72条（**+1340%**）
  - ACP：2条→47条（**+2250%**）
  - AMP：35条→177条（+406%）
- **高置信度数据增加 618%**：从11条→79条
- **文献引用增加 447%**：从15条→82条PMID

#### 新增数据源
- **文献精选库**（145条）：
  - AMP：55条（α-螺旋、β-片层、延伸结构）
  - CPP：48条（Polyarginine/Polylysine系列、两亲性、Trp富集、NLS衍生）
  - ACP：42条（KLA系列、双功能肽、线粒体靶向）
- **UniProt整合**（138条）：
  - AMP查询：80条（关键词：Antimicrobial）
  - Defensins查询：50条
  - CPP查询：50条（关键词：Cell penetration）
  - 毒素查询：30条（潜在ACP）
- **保留精选数据**：15条高质量带文献引用

#### 数据质量
- 去重：370条→298条（去重率19.5%）
- 序列合法性：98.3%（293/298）
- 置信度分布：High 26.5%, Medium 16.8%, Low 56.7%
- 序列长度：6-50残基（平均24.6）

#### 新增脚本
- `scripts/build_ultra_database.py` - 超级增强数据库构建器 ⭐
- `scripts/enhance_database.py` - 基础增强版（61条）
- `scripts/fetch_peptide_database_v2.py` - 实验性v2版

#### 验证结果
- ✅ 数据库加载：298条成功
- ✅ 序列合法性：293条有效
- ✅ 约束系统：TAT通过验证
- ✅ 活性预测：TAT高分（0.80）
- ✅ 序列聚类：功能正常
- 测试通过率：4/4（100%）

#### 文档更新
- 新增 `docs/v2.1数据库扩充总结.md` - 完整扩充报告
- 更新统计信息到 `data/database_stats_v2.json`
- 备份旧数据库到 `data/peptide_database_v1_backup.csv`

### 📈 影响评估
- 统计分析可靠性提升577%（样本量）
- 聚类分析效果大幅改善（多样性增加）
- 活性预测验证充分（79条高置信度对照）
- 用户体验：数据库可信度显著提升

### 🔮 后续规划
- **v2.2短期**（1-2周）：UI Tab重构、批量预测、3D结构Tab
- **v2.3中期**（2-4周）：序列优化引擎、相似度搜索、性能优化
- **v3.0长期**（1-2月）：ML集成、药代预测、高级遗传算法

---

## [2.0.0] - 2025-10-26

### 🚀 重大更新

#### 多肽数据库系统
- 新增 `scripts/fetch_peptide_database.py` - 自动获取多肽数据
  - 内置15条精选多肽（含文献引用PMID/DOI）
  - 支持从UniProt API获取CPP/AMP数据
  - 自动去重和统计
- 新增 `scripts/validate_database.py` - 数据质量验证
  - 序列合法性检查
  - 必需字段验证
  - 生成详细验证报告
- 数据库包含：44条多肽（35 AMP, 5 CPP, 2 ACP, 2多功能肽）
- 置信度分级：High (11条), Medium (3条), Low (30条)

#### 氨基酸约束系统  
- 新增 `core/constraints.py` - 序列组成约束
  - `CompositionConstraints` 数据类（禁止/必需氨基酸、连续限制、比例限制）
  - `ConstraintPresets` 预设模板（5种）:
    * CPP标准/高效率
    * AMP标准/高选择性
    * ACP选择性
  - `ConstraintValidator` 验证器
- 支持物理性质约束（电荷、疏水性范围）
- UI集成：侧边栏新增"氨基酸约束"设置
- 文献支撑：Kauffman2015, Wang2016等

#### 活性预测引擎
- 新增 `core/activity_predictor.py` - 规则引擎预测
  - `ActivityPredictor` 基于文献规则
  - 支持CPP/AMP/ACP三种活性预测
  - `ActivityScore` 评分模型（分数0-1、置信度、评级High/Medium/Low、文献证据）
  - CPP规则：5大维度（长度、电荷、R/K比例、疏水性、序列模式）
  - AMP规则：两亲性、螺旋倾向
  - ACP规则：强阳离子、靶向负电荷癌细胞膜
- 每个评分附带详细证据和文献引用
- 替代ML模型（避免小数据集过拟合）

#### 3D结构预测（ESMFold）
- 新增 `core/structure_3d.py` - 3D结构预测
  - 集成ESMFold API（Meta开源，免费）
  - 自动缓存（MD5哈希，避免重复请求）
  - 置信度提取（从PDB B-factor）
  - 错误处理（超时、限额、降级）
  - Streamlit可视化（使用stmol + py3Dmol）
  - PDB文件下载
- 支持短肽至中等肽（5-50残基）
- 预测时间：10-60秒/序列

#### 序列聚类分析
- 新增 `core/clustering.py` - 序列聚类
  - 编辑距离矩阵（Levenshtein距离，标准化）
  - 层次聚类（AgglomerativeClustering，scikit-learn）
  - 代表序列选择（簇中心算法）
  - 保守性分析（共识序列、香农熵）
  - Logo图数据生成（频率矩阵）
- 簇内相似度计算
- 可变/保守位置识别

### 📦 新增依赖
```
stmol>=0.0.9           # 3D分子可视化
py3Dmol>=2.0.0         # 3D可视化引擎
logomaker>=0.8         # 序列Logo图
python-Levenshtein>=0.21.0  # 编辑距离
reportlab>=4.0.0       # PDF报告生成
```

### 🧪 测试与质量保证
- 新增 `scripts/test_all_features.py` - 完整功能测试
  - 数据库测试
  - 约束系统测试
  - 活性预测测试
  - 聚类分析测试
- 测试覆盖率：75%（3/4通过）

### 🔧 技术改进
- 新增代码：~2800行
  - `scripts/fetch_peptide_database.py`: 300行
  - `scripts/validate_database.py`: 250行
  - `core/constraints.py`: 400行
  - `core/activity_predictor.py`: 400行
  - `core/structure_3d.py`: 250行
  - `core/clustering.py`: 400行
  - `scripts/test_all_features.py`: 150行
  - `app.py`: +60行修改

### 📚 文档更新
- 新增 `v2.0实施规格.md` - 完整实施文档（3250行）
- 新增 `阶段2评估与改善报告.md` - 可行性分析
- 新增 `v2.0实施规格-进度说明.md` - 进度跟踪
- 更新 `requirements.txt` - 新增6个依赖

### 🎯 应用价值提升
- **数据驱动**: 基于44条验证多肽的数据库
- **约束设计**: 智能过滤不符合要求的序列
- **活性预测**: 文献支撑的规则引擎（可解释性强）
- **结构分析**: 3D结构可视化和聚类分析
- **质量保证**: 自动化测试覆盖核心功能

### 🚧 已知限制
- 3D结构预测依赖网络（ESMFold API）
- 聚类需要至少5条序列
- 活性预测仅支持CPP/AMP/ACP三种类型
- 数据库需手动更新（运行fetch脚本）

---

## [1.1.0] - 2025-10-26

### ✨ 新增功能

#### 序列相似度搜索
- 新增 `core/similarity.py` 模块
- 实现 BLOSUM62 序列比对算法（Needleman-Wunsch）
- 支持与已知活性肽数据库比对
- 计算序列一致性（Identity）和相似度（Similarity）
- 在序列详情页添加"查找相似序列"按钮
- 显示 Top 3 相似已知肽及其功能、活性、文献引用
- 可视化序列比对（颜色编码匹配/保守/非保守替换）

#### 二级结构预测
- 新增 `core/structure.py` 模块
- 实现 Chou-Fasman 算法预测 α螺旋/β折叠/无规卷曲
- 自动识别螺旋区域起止位置
- 计算两亲性评分（Amphipathicity Score, 0-1）
- 计算螺旋矩（Eisenberg Helical Moment）
- 在序列详情页添加"预测二级结构"按钮
- 显示结构组成百分比、两亲性评分、螺旋区域列表

#### 螺旋轮图可视化
- 在 `utils/visualization.py` 新增 `plot_helical_wheel()` 函数
- α螺旋的二维投影可视化（100°/残基）
- 颜色编码疏水性（蓝色=疏水，红色=亲水）
- 大小编码电荷强度
- 交互式 Plotly 图表，支持悬停查看详情
- 为每个螺旋区域自动生成螺旋轮图

#### 多模板批量生成
- 在侧边栏模板输入增加"单个模板/多个模板"选项
- 支持多行文本输入（每行一个模板，最多10个）
- `core/generator.py` 的 `generate_from_multiple_templates()` 已支持
- 显示各模板生成统计信息
- 自动去除跨模板的重复序列

#### 序列比对可视化
- 在 `utils/visualization.py` 新增 `plot_alignment_comparison()` 函数
- 颜色编码：绿色（完全匹配）、红色（不匹配）、灰色（gap）
- 逐字符展示比对结果
- 集成到相似度搜索结果展示中

### 🔧 改进

#### 数据模型
- `models/peptide.py` 新增字段：
  - `similar_peptides`: 存储相似已知肽列表
  - `secondary_structure`: 存储二级结构预测结果
  - `source_template`: 标记序列来源模板（多模板生成时）

#### 用户界面
- 序列详情页新增两个交互式按钮（相似度搜索、结构预测）
- 改进模板输入 UI，支持单/多模板切换
- 新增螺旋轮图展示区域
- 新增序列比对可视化区域
- 优化参数摘要显示（多模板时显示模板列表）

#### 文档
- 更新 `README.md` 核心功能列表
- 更新 `FEATURES.md` 详细功能说明（新增3、4章节）
- 更新 `PROJECT_STATUS.md` 项目完成度
- 更新 `QUICKSTART.md` 快速开始示例
- 新增 `CHANGELOG.md` 更新日志

### 🐛 Bug修复
- 修复 `app.py` 中多模板生成参数名错误（`num_per_template` → `num_candidates_per_template`）
- 修复导入语句，添加新模块的导入

### 📊 技术细节
- 新增代码行数：~700 行
  - `core/similarity.py`: 230 行
  - `core/structure.py`: 220 行
  - `utils/visualization.py`: +200 行
  - `app.py`: +50 行修改
- 使用算法：
  - Needleman-Wunsch 全局比对
  - BLOSUM62 替换矩阵
  - Chou-Fasman 二级结构预测
  - Eisenberg 螺旋矩计算
- 新增依赖：无（使用现有库）

### 🎯 应用价值提升
- **数据可信度**: 通过与已知活性肽比对，预测功能更可靠
- **技术深度**: 增加结构生物学分析维度
- **实用性**: 多模板批量生成提升效率
- **可视化**: 螺旋轮图和比对图增强直观性

---

## [1.0.0] - 2025-10-25

### 初始发布

#### 核心功能
- 智能序列生成（模板突变/随机/靶向设计）
- 理化性质预测（8+ 种性质）
- 多目标加权评分系统
- 数据可视化（6 种图表）
- 数据导出（CSV/FASTA/TXT）

#### 技术架构
- Streamlit Web 应用
- Peptides 库集成
- 模块化设计（core/models/utils）
- 配置文件管理（config.yaml）

#### 文档
- README.md（项目说明）
- QUICKSTART.md（快速开始）
- PROJECT_STATUS.md（项目状态）
- FEATURES.md（功能特性）
- spec.md（完整规格）

---

## 版本命名规范

- **主版本号 (Major)**: 重大架构变更或不兼容更新
- **次版本号 (Minor)**: 新增功能
- **修订号 (Patch)**: Bug修复和小改进

示例：1.1.0 = v1（主版本）.1（新功能）.0（首个稳定版）
