# 🧬 PeptideForge - AI驱动的多肽药物设计平台

基于生物计算和机器学习的智能多肽药物序列设计与性质预测平台。

![PeptideForge Banner](https://via.placeholder.com/1200x300/4A90E2/FFFFFF?text=PeptideForge+-+AI+Peptide+Design+Platform)

## 🌟 核心功能

- **🎯 智能序列设计**: 
  - 基于模板突变生成候选序列（支持多模板批量生成）
  - 完全随机序列生成
  - 靶向性质设计
  
- **📊 性质预测**: 
  - 分子量、电荷、等电点计算
  - 溶解度、稳定性评估
  - 疏水性、芳香性分析
  - 细胞穿透能力预测
  - 合成难度评估
  
- **🧬 结构分析** ⭐NEW:
  - 二级结构预测（α螺旋/β折叠）
  - 螺旋轮图可视化（两亲性分析）
  - 螺旋矩与两亲性评分
  
- **🔍 相似度搜索** ⭐NEW:
  - BLOSUM62序列比对
  - 与已知活性肽数据库比对
  - 序列一致性与相似度评分
  
- **🏆 智能评分**: 
  - 多目标加权评分系统
  - 可自定义权重配置
  - 自动排序筛选
  
- **📈 可视化分析**: 
  - 性质分布直方图
  - 多维雷达图
  - 序列比对可视化
  - 螺旋轮图（Helical Wheel）
  - 氨基酸组成分析
  
- **💾 数据导出**: 
  - CSV格式批量导出
  - FASTA序列格式
  - 完整属性报告

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 4GB+ RAM (8GB推荐)
- Windows/Linux/macOS

### 安装步骤

1. **克隆或下载项目**
```bash
cd peptide-forge
```

2. **创建虚拟环境** (推荐)
```powershell
# Windows PowerShell
python -m venv venv
venv\Scripts\activate
```

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **运行应用**
```bash
streamlit run app.py
```

5. **访问界面**
浏览器自动打开 `http://localhost:8501`

## 📖 使用指南

### 1. 模板序列突变
适合基于已知活性肽进行优化：
- 输入模板序列（例如：`YGRKKRRQRRR`）
- 设置候选数量：50-200条
- 设置突变率：0.2-0.5
- 点击"开始生成"

**应用场景**：
- 细胞穿透肽优化
- 抗菌肽改造
- 激素类似物设计

### 2. 随机生成
探索新颖序列空间：
- 设置序列长度：5-30个氨基酸
- 设置生成数量
- 系统自动生成并评分

**应用场景**：
- 新颖序列发现
- 序列空间探索
- 初步筛选

### 3. 靶向设计
针对特定性质优化：
- 选择目标性质（电荷、疏水性等）
- 设置目标值范围
- 生成符合要求的候选序列

**应用场景**：
- 定向设计带正电CPP
- 两亲性抗菌肽
- 特定分子量范围

## 🧪 示例案例

### 案例1: 细胞穿透肽设计
```
模板: YGRKKRRQRRR (TAT peptide)
候选数: 100
突变率: 0.3
突变位置: 不限

预期结果: 
- 生成高阳离子性变体
- 净电荷 +4 到 +8
- 保持CPP活性
```

### 案例2: 抗菌肽优化
```
模板: KLALKLALKALKAALKLA
长度: 15-20
目标: 两亲性结构

预期结果:
- 疏水性/亲水性平衡
- α-螺旋结构倾向
- 优化抗菌活性
```

### 案例3: 短肽药物设计
```
方法: 随机生成
长度: 8-12
筛选条件:
- 分子量 < 1500 Da
- 溶解度高
- 稳定性指数 < 40

预期结果:
- 可口服吸收
- 代谢稳定
- 易于合成
```

## 📊 技术架构

```
用户输入 → 序列生成器 → 性质预测器 → 评分系统 → 结果展示
                                    ↓
                             数据导出/可视化
```

### 核心算法

1. **序列生成**：保守突变策略
   - 疏水性氨基酸互换（I↔L↔V）
   - 极性氨基酸互换（S↔T）
   - 带电氨基酸互换（K↔R）

2. **性质预测**：基于`peptides`库
   - Kyte-Doolittle疏水性
   - Guruprasad稳定性指数
   - Ikai脂肪族指数

3. **评分系统**：多目标加权
   ```
   总分 = 0.3×溶解度 + 0.3×稳定性 + 0.2×可合成性 + 0.2×新颖性
   ```

## 📁 项目结构

```
peptide-forge/
├── app.py                      # Streamlit主应用
├── requirements.txt            # 依赖包
├── config.yaml                # 配置文件
├── README.md                  # 本文档
│
├── core/                      # 核心功能
│   ├── generator.py          # 序列生成
│   ├── predictor.py          # 性质预测
│   ├── scorer.py             # 评分排序
│   └── embedder.py           # ESM-2嵌入(可选)
│
├── models/                    # 数据模型
│   ├── peptide.py            # Peptide类
│   └── config.py             # 配置类
│
├── utils/                     # 工具函数
│   ├── amino_acids.py        # 氨基酸常量
│   ├── visualization.py      # 可视化
│   └── validators.py         # 输入验证
│
├── data/                      # 数据文件
│   ├── known_peptides.csv    # 已知活性肽
│   └── amino_acid_props.json # 氨基酸属性
│
└── tests/                     # 单元测试
    ├── test_generator.py
    └── test_predictor.py
```

## ⚙️ 配置说明

编辑 `config.yaml` 自定义参数：

```yaml
generation:
  default_num_candidates: 100    # 默认生成数量
  mutation_rate: 0.3             # 突变概率
  
scoring:
  weights:
    solubility: 0.3              # 溶解度权重
    stability: 0.3               # 稳定性权重
    synthesizability: 0.2        # 可合成性权重
    novelty: 0.2                 # 新颖性权重
```

## 🔧 高级功能

### ESM-2蛋白质语言模型（可选）

如需使用ESM-2进行序列嵌入和相似度分析：

1. 安装PyTorch和Transformers：
```bash
pip install torch transformers
```

2. 编辑 `config.yaml`：
```yaml
model:
  enabled: true
  device: "cuda"  # 或 "cpu"
```

**注意**：首次运行会下载~500MB模型文件

### 3D结构预测

集成ESMFold API进行结构预测：
- 在"3D结构"标签页选择序列
- 点击"预测结构"
- 查看交互式3D模型

## 🐛 故障排除

### 问题1: 依赖安装失败
```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2: Streamlit端口占用
```bash
streamlit run app.py --server.port 8502
```

### 问题3: 性质计算错误
确保序列只包含标准20种氨基酸（大写字母）

### 问题4: 可视化显示异常
```bash
# 重装matplotlib
pip uninstall matplotlib
pip install matplotlib==3.7.2
```

## 📚 参考文献

1. **Peptides库**: https://github.com/althonos/peptides.py
2. **ESM-2模型**: Evolutionary Scale Modeling (Meta AI)
3. **氨基酸性质**: Kyte & Doolittle (1982)
4. **稳定性指数**: Guruprasad et al. (1990)

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 👥 作者与致谢

**开发团队**：
- 项目负责人: [您的名字]
- 技术支持: [团队成员]

**特别感谢**：
- ESM-2 by Meta AI Research
- Peptides.py by @althonos
- Streamlit团队
- Biopython社区

## 📧 联系方式

- 项目主页: [GitHub链接]
- 问题反馈: [Issues链接]
- 邮箱: [your.email@example.com]

---

⭐ 如果这个项目对您有帮助，欢迎给个Star！
