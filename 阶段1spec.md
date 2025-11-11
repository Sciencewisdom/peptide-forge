我来创建一个分阶段的详细spec文档：

```markdown
# PeptideForge 分阶段开发规格书
## Phased Development Specification

**版本**: 2.0
**日期**: 2025-01-XX
**目标**: 从功能性原型 → 研究级工具 → 商业化平台

---

## 📊 项目成熟度路线图

```
当前状态 (v1.0)               目标状态
    ↓                          ↓
功能性原型 ━━━→ 研究级工具 ━━━→ 商业化平台
  (1周)        (2-3周)        (2-3月)
   85%          竞赛版          产品化
```

---

## 🎯 阶段划分原则

| 阶段 | 时间 | 目标 | 验收标准 |
|------|------|------|----------|
| **A-紧急** | 1-2天 | 竞赛展示 | 功能演示流畅 + 数据可信 |
| **B-重要** | 3-5天 | 研究实用 | 研究者愿意日常使用 |
| **C-长期** | 2-4周 | 技术深化 | 预测准确率可发表 |
| **D-战略** | 2-3月 | 产品化 | 可商业化部署 |

---

# 🔥 阶段A：竞赛冲刺版（1-2天）

**核心目标**: 让评委相信"这个工具真的有用"

## A1. 数据可信度增强 ⭐⭐⭐⭐⭐

### 功能: 扩充已知活性肽数据库

**当前问题**:
```csv
# data/known_peptides.csv 只有10条，不够有说服力
TAT,YGRKKRRQRRR,CPP,...
```

**改进方案**:
```python
# 1. 数据来源
来源1: CPPsite 2.0 (http://crdd.osdd.net/raghava/cppsite/)
  → 细胞穿透肽: ~1000条 + 实验数据

来源2: DRAMP 3.0 (http://dramp.cpu-bioinfor.org/)
  → 抗菌肽: ~5000条 + MIC值

来源3: HemoPI (http://crdd.osdd.net/raghava/hemopi/)
  → 溶血肽: ~1000条 + HC50值

来源4: TumorHPD (http://crdd.osdd.net/raghava/tumorhpd/)
  → 抗肿瘤肽: ~800条 + IC50值

# 2. 新数据库结构
peptide_id,sequence,type,activity_metric,value,reference,pmid
CPP001,YGRKKRRQRRR,CPP,EC50,5.2,Vives1997,9363941
AMP001,GIGKFLHSAKKFGKAFVGEIMNS,AMP,MIC,2,Zasloff1987,3809176
...
```

**实施步骤**:
1. **数据采集** (2小时)
   ```python
   # scripts/data_collection.py
   import requests
   from bs4 import BeautifulSoup
 
   def scrape_cppsite():
       """爬取CPPsite数据"""
       url = "http://crdd.osdd.net/raghava/cppsite/browse.php"
       # 解析表格，提取序列和活性
     
   def scrape_dramp():
       """爬取DRAMP数据"""
       # 使用官方下载数据
   ```

2. **数据清洗** (1小时)
   ```python
   # scripts/clean_peptide_data.py
   import pandas as pd
 
   def clean_and_merge():
       cpp_df = pd.read_csv('raw/cppsite.csv')
       amp_df = pd.read_csv('raw/dramp.csv')
     
       # 标准化格式
       # 去重
       # 验证序列合法性
     
       merged = pd.concat([cpp_df, amp_df])
       merged.to_csv('data/peptide_database.csv')
   ```

3. **数据库索引** (30分钟)
   ```python
   # utils/database.py
   import sqlite3
 
   class PeptideDB:
       def __init__(self, db_path='data/peptides.db'):
           self.conn = sqlite3.connect(db_path)
           self._create_tables()
     
       def search_by_sequence(self, seq, threshold=0.8):
           """序列相似度搜索"""
         
       def search_by_type(self, peptide_type):
           """按类型筛选"""
         
       def get_statistics(self):
           """数据库统计"""
   ```

**验收标准**:
- ✅ 数据库包含至少500条有实验数据的肽
- ✅ 支持按类型(CPP/AMP/ACP)筛选
- ✅ 每条序列有文献PMID引用

**竞赛价值**: +30分（数据可信度）

---

## A2. 序列相似度搜索 ⭐⭐⭐⭐⭐

### 功能: 将生成序列与已知活性肽对比

**当前缺失**:
```
生成序列: YKRKKRRQRRG
↓
总分: 78.5  ← 这个分数意味着什么？
```

**改进后**:
```
生成序列: YKRKKRRQRRG
↓
总分: 78.5
相似已知肽:
  1. TAT (95%相似) → CPP活性: EC50=5.2μM [Vives1997]
  2. Penetratin (72%相似) → CPP活性: 高 [Derossi1994]
推荐理由: 与已知高活性CPP结构相似，电荷分布接近
```

**实施方案**:

```python
# core/similarity.py
from Bio import pairwise2
from Bio.Align import substitution_matrices
import numpy as np

class SimilaritySearcher:
    def __init__(self, database):
        """
        参数:
            database: PeptideDB实例
        """
        self.db = database
        self.blosum62 = substitution_matrices.load("BLOSUM62")
  
    def find_similar(self, query_seq, top_k=5, min_identity=0.5):
        """
        查找相似序列
      
        返回:
            List[Dict]: [
                {
                    'db_id': 'CPP001',
                    'sequence': 'YGRKKRRQRRR',
                    'identity': 0.95,
                    'similarity': 0.87,
                    'type': 'CPP',
                    'activity': 'EC50=5.2μM',
                    'reference': 'Vives1997'
                },
                ...
            ]
        """
        results = []
      
        for db_peptide in self.db.get_all():
            # 全局比对
            alignment = pairwise2.align.globalds(
                query_seq, 
                db_peptide.sequence,
                self.blosum62, 
                -10, -0.5,  # gap penalties
                one_alignment_only=True
            )[0]
          
            identity = self._calculate_identity(alignment)
            similarity = self._calculate_similarity(alignment)
          
            if identity >= min_identity:
                results.append({
                    'db_id': db_peptide.id,
                    'sequence': db_peptide.sequence,
                    'identity': identity,
                    'similarity': similarity,
                    'type': db_peptide.type,
                    'activity': db_peptide.activity_value,
                    'reference': db_peptide.reference
                })
      
        # 按相似度排序
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:top_k]
  
    def _calculate_identity(self, alignment):
        """计算序列一致性"""
        seq1, seq2, score, begin, end = alignment
        matches = sum(a == b for a, b in zip(seq1, seq2) if a != '-' and b != '-')
        length = len([a for a in seq1 if a != '-'])
        return matches / length
  
    def _calculate_similarity(self, alignment):
        """计算BLOSUM62相似度"""
        seq1, seq2, score, begin, end = alignment
        max_score = sum(self.blosum62[a][a] for a in seq1 if a != '-')
        return score / max_score if max_score > 0 else 0

# 集成到Peptide类
class PeptideSequence:
    def __init__(self, sequence, ...):
        # ... 现有代码 ...
        self.similar_peptides = None  # 新增字段
  
    def find_similar_known_peptides(self, database, top_k=3):
        """查找相似已知肽"""
        searcher = SimilaritySearcher(database)
        self.similar_peptides = searcher.find_similar(
            self.sequence, 
            top_k=top_k
        )
        return self.similar_peptides
```

**UI集成**:

```python
# app.py - 在序列详情标签页添加

st.subheader("🔍 相似已知活性肽")

if selected_peptide.similar_peptides:
    for i, sim_pep in enumerate(selected_peptide.similar_peptides, 1):
        with st.expander(
            f"#{i} {sim_pep['db_id']} - "
            f"{sim_pep['identity']*100:.1f}% 一致性"
        ):
            col1, col2 = st.columns([2, 1])
          
            with col1:
                st.code(sim_pep['sequence'], language=None)
              
                # 序列比对可视化
                alignment_fig = visualize_alignment(
                    selected_peptide.sequence,
                    sim_pep['sequence']
                )
                st.plotly_chart(alignment_fig)
          
            with col2:
                st.metric("类型", sim_pep['type'])
                st.metric("实验活性", sim_pep['activity'])
                st.markdown(f"**文献**: {sim_pep['reference']}")
              
                # 性质对比雷达图
                radar_fig = compare_properties(
                    selected_peptide,
                    sim_pep
                )
                st.plotly_chart(radar_fig)
else:
    if st.button("查找相似肽"):
        with st.spinner("搜索数据库..."):
            selected_peptide.find_similar_known_peptides(
                st.session_state.peptide_db,
                top_k=3
            )
            st.rerun()
```

**可视化函数**:

```python
# utils/visualization.py 新增

def visualize_alignment(seq1, seq2):
    """可视化序列比对"""
    from Bio import pairwise2
    from Bio.Align import substitution_matrices
  
    blosum62 = substitution_matrices.load("BLOSUM62")
    alignment = pairwise2.align.globalds(
        seq1, seq2, blosum62, -10, -0.5
    )[0]
  
    aligned_seq1, aligned_seq2, score, begin, end = alignment
  
    # 创建比对可视化
    colors = []
    for a, b in zip(aligned_seq1, aligned_seq2):
        if a == b:
            colors.append('green')  # 完全匹配
        elif a != '-' and b != '-':
            if blosum62[a][b] > 0:
                colors.append('yellow')  # 保守替换
            else:
                colors.append('red')  # 非保守替换
        else:
            colors.append('gray')  # gap
  
    fig = go.Figure()
  
    # 添加序列1
    fig.add_trace(go.Scatter(
        x=list(range(len(aligned_seq1))),
        y=[1] * len(aligned_seq1),
        text=list(aligned_seq1),
        mode='text',
        textfont=dict(size=14, color=colors),
        name='查询序列'
    ))
  
    # 添加序列2
    fig.add_trace(go.Scatter(
        x=list(range(len(aligned_seq2))),
        y=[0] * len(aligned_seq2),
        text=list(aligned_seq2),
        mode='text',
        textfont=dict(size=14, color=colors),
        name='数据库序列'
    ))
  
    fig.update_layout(
        title=f'序列比对 (Score: {score:.1f})',
        showlegend=True,
        height=200,
        yaxis=dict(showticklabels=False, range=[-0.5, 1.5])
    )
  
    return fig

def compare_properties(peptide1, peptide2_data):
    """性质对比雷达图"""
    properties = ['分子量', '电荷', '疏水性', '稳定性', '溶解度']
  
    # 归一化值（0-1范围）
    values1 = normalize_properties(peptide1)
    values2 = normalize_properties(peptide2_data)
  
    fig = go.Figure()
  
    fig.add_trace(go.Scatterpolar(
        r=values1,
        theta=properties,
        fill='toself',
        name='生成序列'
    ))
  
    fig.add_trace(go.Scatterpolar(
        r=values2,
        theta=properties,
        fill='toself',
        name='已知活性肽'
    ))
  
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True,
        height=400
    )
  
    return fig
```

**验收标准**:
- ✅ 每条生成序列自动匹配Top 3相似已知肽
- ✅ 显示序列比对可视化（匹配/保守/非保守）
- ✅ 显示已知肽的实验活性数据
- ✅ 性质雷达图对比

**竞赛价值**: +40分（实用性+可信度）

---

## A3. 二级结构预测 ⭐⭐⭐⭐

### 功能: 预测α螺旋/β折叠/螺旋轮图

**研究意义**:
- CPP设计: 两亲性α螺旋是关键
- AMP设计: β折叠影响膜穿透
- 结构稳定性: 预测构象

**实施方案**:

```python
# core/structure.py
import numpy as np
from dataclasses import dataclass

@dataclass
class SecondaryStructure:
    helix_percentage: float
    sheet_percentage: float
    coil_percentage: float
    helix_positions: list  # 螺旋区域 [(start, end), ...]
    amphipathicity: float  # 两亲性评分
    helical_moment: float  # 螺旋矩

class StructurePredictor:
    """二级结构预测器"""
  
    def __init__(self):
        # Chou-Fasman参数
        self.helix_propensity = {
            'A': 1.42, 'L': 1.21, 'M': 1.45, 'E': 1.51, 'K': 1.16,
            'R': 0.98, 'Q': 1.11, 'D': 1.01, 'N': 0.67, 'F': 1.13,
            'Y': 0.69, 'W': 1.08, 'I': 1.08, 'V': 1.06, 'S': 0.77,
            'T': 0.83, 'C': 0.70, 'P': 0.57, 'H': 1.00, 'G': 0.57
        }
      
        self.sheet_propensity = {
            'V': 1.70, 'I': 1.60, 'Y': 1.47, 'F': 1.38, 'W': 1.37,
            'L': 1.30, 'T': 1.19, 'C': 1.19, 'Q': 1.10, 'M': 1.05,
            'A': 0.83, 'R': 0.93, 'N': 0.89, 'D': 0.54, 'E': 0.37,
            'K': 0.74, 'S': 0.75, 'H': 0.87, 'G': 0.75, 'P': 0.55
        }
  
    def predict(self, sequence):
        """预测二级结构"""
        # 使用Chou-Fasman算法
        helix_scores = self._calculate_helix_scores(sequence)
        sheet_scores = self._calculate_sheet_scores(sequence)
      
        # 识别螺旋区域
        helix_positions = self._find_helices(helix_scores)
      
        # 计算百分比
        helix_pct = sum(end - start for start, end in helix_positions) / len(sequence)
        sheet_pct = 0.2  # 简化计算
        coil_pct = 1.0 - helix_pct - sheet_pct
      
        # 计算两亲性（仅对螺旋区域）
        amphipathicity = self._calculate_amphipathicity(sequence, helix_positions)
        helical_moment = self._calculate_helical_moment(sequence, helix_positions)
      
        return SecondaryStructure(
            helix_percentage=helix_pct,
            sheet_percentage=sheet_pct,
            coil_percentage=coil_pct,
            helix_positions=helix_positions,
            amphipathicity=amphipathicity,
            helical_moment=helical_moment
        )
  
    def _calculate_helix_scores(self, sequence, window=6):
        """计算每个位置的螺旋倾向"""
        scores = []
        for i in range(len(sequence)):
            window_seq = sequence[max(0, i-window//2):min(len(sequence), i+window//2+1)]
            avg_propensity = np.mean([self.helix_propensity.get(aa, 1.0) for aa in window_seq])
            scores.append(avg_propensity)
        return scores
  
    def _find_helices(self, scores, threshold=1.0, min_length=4):
        """识别螺旋区域"""
        helices = []
        in_helix = False
        start = 0
      
        for i, score in enumerate(scores):
            if score > threshold and not in_helix:
                start = i
                in_helix = True
            elif score <= threshold and in_helix:
                if i - start >= min_length:
                    helices.append((start, i))
                in_helix = False
      
        if in_helix and len(scores) - start >= min_length:
            helices.append((start, len(scores)))
      
        return helices
  
    def _calculate_amphipathicity(self, sequence, helix_positions):
        """计算两亲性（基于螺旋轮投影）"""
        from utils.amino_acids import AMINO_ACID_PROPERTIES
      
        if not helix_positions:
            return 0.0
      
        # 使用最长的螺旋
        longest_helix = max(helix_positions, key=lambda x: x[1] - x[0])
        helix_seq = sequence[longest_helix[0]:longest_helix[1]]
      
        # 投影到螺旋轮（100度/残基）
        angle = 100  # α螺旋角度
        hydrophobic_vector = [0, 0]
        hydrophilic_vector = [0, 0]
      
        for i, aa in enumerate(helix_seq):
            theta = np.radians(i * angle)
            x = np.cos(theta)
            y = np.sin(theta)
          
            hydrophobicity = AMINO_ACID_PROPERTIES[aa]['hydrophobicity']
          
            if hydrophobicity > 0:
                hydrophobic_vector[0] += x * hydrophobicity
                hydrophobic_vector[1] += y * hydrophobicity
            else:
                hydrophilic_vector[0] += x * abs(hydrophobicity)
                hydrophilic_vector[1] += y * abs(hydrophobicity)
      
        # 计算向量夹角
        hphob_mag = np.linalg.norm(hydrophobic_vector)
        hphil_mag = np.linalg.norm(hydrophilic_vector)
      
        if hphob_mag == 0 or hphil_mag == 0:
            return 0.0
      
        # 归一化（0-1范围，1表示完美两亲性）
        separation = 1 - abs(np.dot(hydrophobic_vector, hydrophilic_vector)) / (hphob_mag * hphil_mag)
      
        return separation
  
    def _calculate_helical_moment(self, sequence, helix_positions):
        """计算螺旋矩（Eisenberg, 1982）"""
        if not helix_positions:
            return 0.0
      
        from utils.amino_acids import AMINO_ACID_PROPERTIES
      
        longest_helix = max(helix_positions, key=lambda x: x[1] - x[0])
        helix_seq = sequence[longest_helix[0]:longest_helix[1]]
      
        angle = 100  # α螺旋
        sum_x = 0
        sum_y = 0
      
        for i, aa in enumerate(helix_seq):
            theta = np.radians(i * angle)
            hydrophobicity = AMINO_ACID_PROPERTIES[aa]['hydrophobicity']
            sum_x += hydrophobicity * np.cos(theta)
            sum_y += hydrophobicity * np.sin(theta)
      
        moment = np.sqrt(sum_x**2 + sum_y**2) / len(helix_seq)
        return moment

# 可视化: 螺旋轮图
def plot_helical_wheel(sequence, start=0, end=None):
    """绘制螺旋轮图"""
    if end is None:
        end = len(sequence)
  
    helix_seq = sequence[start:end]
  
    from utils.amino_acids import AMINO_ACID_PROPERTIES
  
    fig = go.Figure()
  
    angle = 100  # α螺旋角度
    for i, aa in enumerate(helix_seq):
        theta = np.radians(i * angle)
        x = np.cos(theta)
        y = np.sin(theta)
      
        # 颜色编码（疏水性）
        hydrophobicity = AMINO_ACID_PROPERTIES[aa]['hydrophobicity']
        color = 'blue' if hydrophobicity > 0 else 'red'
      
        # 大小编码（电荷）
        charge = AMINO_ACID_PROPERTIES[aa]['charge']
        size = 20 + abs(charge) * 10
      
        fig.add_trace(go.Scatter(
            x=[x],
            y=[y],
            mode='markers+text',
            marker=dict(size=size, color=color, opacity=0.6),
            text=[aa],
            textposition='middle center',
            textfont=dict(size=14, color='white' if color == 'blue' else 'black'),
            name=aa,
            showlegend=False,
            hovertemplate=f'<b>{aa}</b><br>位置: {i+start+1}<br>疏水性: {hydrophobicity:.2f}<extra></extra>'
        ))
  
    # 添加分隔线（疏水/亲水面）
    fig.add_shape(
        type="line",
        x0=-1.2, y0=0, x1=1.2, y1=0,
        line=dict(color="gray", width=2, dash="dash")
    )
  
    fig.update_layout(
        title=f'螺旋轮图: {sequence[start:end]}',
        xaxis=dict(scaleanchor="y", scaleratio=1, showgrid=False, zeroline=False),
        yaxis=dict(showgrid=False, zeroline=False),
        height=500,
        width=500
    )
  
    return fig
```

**UI集成**:

```python
# app.py - 在序列详情页添加

st.subheader("🧬 二级结构预测")

struct_predictor = StructurePredictor()
structure = struct_predictor.predict(selected_peptide.sequence)

col1, col2, col3 = st.columns(3)
col1.metric("α螺旋", f"{structure.helix_percentage*100:.1f}%")
col2.metric("β折叠", f"{structure.sheet_percentage*100:.1f}%")
col3.metric("无规卷曲", f"{structure.coil_percentage*100:.1f}%")

col1, col2 = st.columns(2)
col1.metric("两亲性评分", f"{structure.amphipathicity:.3f}")
col2.metric("螺旋矩", f"{structure.helical_moment:.3f}")

# 可视化螺旋区域
if structure.helix_positions:
    st.markdown("**螺旋区域:**")
    for i, (start, end) in enumerate(structure.helix_positions, 1):
        helix_seq = selected_peptide.sequence[start:end]
        st.code(f"#{i}: 位置 {start+1}-{end} → {helix_seq}")
      
        # 螺旋轮图
        wheel_fig = plot_helical_wheel(selected_peptide.sequence, start, end)
        st.plotly_chart(wheel_fig, use_container_width=True)
else:
    st.info("未检测到明显的螺旋结构")
```

**验收标准**:
- ✅ 预测α螺旋/β折叠百分比
- ✅ 识别螺旋区域位置
- ✅ 计算两亲性评分
- ✅ 绘制螺旋轮图（颜色编码疏水性）

**竞赛价值**: +35分（技术深度+视觉效果）

---

## A4. 批量模板支持 ⭐⭐⭐

### 功能: 一次输入多个模板

**当前限制**:
```python
# 只能输入一个模板
template = st.text_input("模板序列", "YGRKKRRQRRR")
```

**改进后**:
```python
# 支持多行输入
templates = st.text_area(
    "模板序列（每行一个）",
    value="YGRKKRRQRRR\nRRRRRRRR\nKLALKLALKALKAALKLA"
)
```

**实施方案**:

```python
# core/generator.py 修改

class PeptideGenerator:
    def generate_from_templates(self, templates, num_per_template=50, **kwargs):
        """
        从多个模板生成
      
        参数:
            templates: List[str] 或 str (多行文本)
            num_per_template: 每个模板生成数量
      
        返回:
            Dict[str, List[PeptideSequence]]  # 按模板分组
        """
        # 解析输入
        if isinstance(templates, str):
            template_list = [t.strip() for t in templates.split('\n') if t.strip()]
        else:
            template_list = templates
      
        results = {}
      
        for template in template_list:
            # 验证模板
            if not self._is_valid_sequence(template):
                st.warning(f"⚠️ 跳过无效模板: {template}")
                continue
          
            # 生成变体
            variants = self.generate_variants(
                template=template,
                num_candidates=num_per_template,
                **kwargs
            )
          
            results[template] = variants
      
        return results

# app.py 修改

st.subheader("📝 输入模板序列")

input_mode = st.radio(
    "输入方式",
    options=["单个模板", "多个模板", "从文件上传"],
    horizontal=True
)

if input_mode == "单个模板":
    template = st.text_input("模板序列", value="YGRKKRRQRRR")
    templates = [template]

elif input_mode == "多个模板":
    templates_text = st.text_area(
        "模板序列（每行一个）",
        value="YGRKKRRQRRR\nRRRRRRRR\nKLALKLALKALKAALKLA",
        height=150,
        help="每行输入一个序列，可以输入3-10个模板"
    )
    templates = [t.strip() for t in templates_text.split('\n') if t.strip()]
  
    st.info(f"📊 共 {len(templates)} 个模板序列")

elif input_mode == "从文件上传":
    uploaded_file = st.file_uploader(
        "上传FASTA文件",
        type=['fasta', 'fa', 'txt']
    )
  
    if uploaded_file:
        from Bio import SeqIO
        templates = [str(record.seq) for record in SeqIO.parse(uploaded_file, "fasta")]
        st.success(f"✅ 加载了 {len(templates)} 条序列")
    else:
        templates = []

# 生成按钮
if st.button("🚀 开始生成", type="primary"):
    if not templates:
        st.error("❌ 请先输入模板序列")
    else:
        with st.spinner("正在生成变体..."):
            generator = PeptideGenerator()
          
            # 批量生成
            results_by_template = generator.generate_from_templates(
                templates=templates,
                num_per_template=num_candidates // len(templates),
                mutation_rate=mutation_rate,
                max_mutations=max_mutations
            )
          
            # 合并结果
            all_peptides = []
            for template, peptides in results_by_template.items():
                for pep in peptides:
                    pep.source_template = template  # 标记来源
                    all_peptides.append(pep)
          
            # 存储到session_state
            st.session_state.peptides = all_peptides
            st.session_state.results_by_template = results_by_template
      
        st.success(f"✅ 生成完成！共 {len(all_peptides)} 条序列")
      
        # 显示分组统计
        st.subheader("📊 各模板生成统计")
      
        stats_data = []
        for template, peptides in results_by_template.items():
            stats_data.append({
                '模板': template[:20] + '...' if len(template) > 20 else template,
                '生成数': len(peptides),
                '平均分数': np.mean([p.score for p in peptides]),
                '最高分': max([p.score for p in peptides])
            })
      
        st.dataframe(pd.DataFrame(stats_data), use_container_width=True)
```

**验收标准**:
- ✅ 支持多行文本输入（3-10个模板）
- ✅ 支持FASTA文件上传
- ✅ 显示各模板生成统计
- ✅ 结果可按模板分组查看

**竞赛价值**: +15分（实用性）

---

## A5. 氨基酸组成限制 ⭐⭐⭐

### 功能: 控制生成序列的氨基酸组成

**研究需求**:
```python
# CPP设计: 必须富含R/K，避免C
禁止: ['C', 'M']  # 易氧化
必须含有: ['R', 'K']  # 至少5个
最大连续: {'R': 3, 'K': 3}  # 避免RRR...

# 抗菌肽: 控制疏水/亲水平衡
疏水残基: ['L', 'I', 'V', 'A', 'F'] → 占比30-50%
阳离子: ['R', 'K'] → 占比20-40%
```

**实施方案**:

```python
# core/generator.py 新增

@dataclass
class CompositionConstraints:
    """氨基酸组成约束"""
    forbidden: List[str] = None          # 禁止的氨基酸
    required: Dict[str, int] = None      # 必须含有的氨基酸及最小数量
    max_consecutive: Dict[str, int] = None  # 最大连续重复
    composition_range: Dict[str, tuple] = None  # 氨基酸组成比例范围
  
    def __post_init__(self):
        self.forbidden = self.forbidden or []
        self.required = self.required or {}
        self.max_consecutive = self.max_consecutive or {}
        self.composition_range = self.composition_range or {}

class PeptideGenerator:
    def generate_with_constraints(
        self, 
        constraints: CompositionConstraints,
        **kwargs
    ):
        """带约束条件的生成"""
        candidates = []
        max_attempts = kwargs.get('num_candidates', 100) * 10  # 尝试10倍数量
        attempts = 0
      
        while len(candidates) < kwargs.get('num_candidates', 100) and attempts < max_attempts:
            # 生成候选序列
            peptide = self._generate_one(**kwargs)
          
            # 检查约束
            if self._check_constraints(peptide.sequence, constraints):
                candidates.append(peptide)
          
            attempts += 1
      
        if len(candidates) < kwargs.get('num_candidates', 100):
            st.warning(
                f"⚠️ 约束条件较严格，仅生成了 {len(candidates)} 条序列"
            )
      
        return candidates
  
    def _check_constraints(self, sequence, constraints):
        """检查序列是否满足约束"""
        # 1. 禁止氨基酸
        if any(aa in sequence for aa in constraints.forbidden):
            return False
      
        # 2. 必须含有
        from collections import Counter
        aa_counts = Counter(sequence)
        for aa, min_count in constraints.required.items():
            if aa_counts.get(aa, 0) < min_count:
                return False
      
        # 3. 最大连续
        for aa, max_consec in constraints.max_consecutive.items():
            if aa * (max_consec + 1) in sequence:
                return False
      
        # 4. 组成比例
        for aa_group, (min_pct, max_pct) in constraints.composition_range.items():
            if isinstance(aa_group, str):
                aa_group = [aa_group]
          
            count = sum(aa_counts.get(aa, 0) for aa in aa_group)
            pct = count / len(sequence)
          
            if not (min_pct <= pct <= max_pct):
                return False
      
        return True

# app.py UI

with st.expander("⚙️ 高级约束（可选）", expanded=False):
    st.markdown("### 氨基酸组成控制")
  
    # 禁止氨基酸
    forbidden_aa = st.multiselect(
        "禁止的氨基酸",
        options=list('ACDEFGHIKLMNPQRSTVWY'),
        default=['C'],  # 默认禁止半胱氨酸
        help="这些氨基酸不会出现在生成的序列中"
    )
  
    # 必须含有
    st.markdown("**必须含有（最小数量）:**")
    col1, col2 = st.columns(2)
  
    with col1:
        required_R = st.number_input("精氨酸 (R)", min_value=0, max_value=10, value=0)
        required_K = st.number_input("赖氨酸 (K)", min_value=0, max_value=10, value=0)
  
    with col2:
        required_L = st.number_input("亮氨酸 (L)", min_value=0, max_value=10, value=0)
        required_A = st.number_input("丙氨酸 (A)", min_value=0, max_value=10, value=0)
  
    required = {}
    if required_R > 0: required['R'] = required_R
    if required_K > 0: required['K'] = required_K
    if required_L > 0: required['L'] = required_L
    if required_A > 0: required['A'] = required_A
  
    # 最大连续
    max_consecutive = st.number_input(
        "最大连续重复数",
        min_value=2,
        max_value=5,
        value=3,
        help="避免 RRR... 这样的长串重复"
    )
  
    # 组成比例（预设模式）
    composition_preset = st.selectbox(
        "组成比例预设",
        options=["无限制", "CPP（富含R/K）", "AMP（两亲性）", "自定义"],
        help="选择适合您应用的预设"
    )
  
    composition_range = {}
    if composition_preset == "CPP（富含R/K）":
        composition_range = {
            'RK': (0.3, 0.6),  # 阳离子30-60%
            'GAVLIM': (0.2, 0.4)  # 疏水20-40%
        }
    elif composition_preset == "AMP（两亲性）":
        composition_range = {
            'RK': (0.2, 0.4),
            'GAVLIMFYW': (0.3, 0.5)
        }
    elif composition_preset == "自定义":
        st.markdown("**自定义比例范围:**")
        # 添加滑块...
  
    # 构建约束对象
    constraints = CompositionConstraints(
        forbidden=forbidden_aa,
        required=required,
        max_consecutive={aa: max_consecutive for aa in 'RK'},
        composition_range=composition_range
    )

# 生成时应用约束
if st.button("🚀 开始生成"):
    with st.spinner("正在生成..."):
        generator = PeptideGenerator()
      
        if constraints.forbidden or constraints.required:
            # 使用约束生成
            peptides = generator.generate_with_constraints(
                constraints=constraints,
                template=template,
                num_candidates=num_candidates,
                ...
            )
        else:
            # 常规生成
            peptides = generator.generate_variants(...)
```

**验收标准**:
- ✅ 支持禁止特定氨基酸
- ✅ 支持必须含有特定氨基酸（最小数量）
- ✅ 支持最大连续重复限制
- ✅ 支持组成比例范围控制
- ✅ 有CPP/AMP等预设模式

**竞赛价值**: +20分（专业性+实用性）

---

## 📦 阶段A总结

**完成时间**: 1-2天
**增加的代码量**: ~1500行
**数据准备**: 500+ 条已知活性肽

**验收清单**:
- [ ] 数据库包含500+条带实验数据的肽
- [ ] 序列相似度搜索功能正常
- [ ] 二级结构预测准确
- [ ] 螺旋轮图可视化美观
- [ ] 支持多模板批量生成
- [ ] 氨基酸组成约束生效

**竞赛优势提升**:
- 数据可信度: ⭐⭐⭐⭐⭐
- 技术深度: ⭐⭐⭐⭐
- 实用价值: ⭐⭐⭐⭐⭐
- 视觉效果: ⭐⭐⭐⭐

**预期效果**:
> "这个工具不仅能生成序列，还能告诉我哪些序列最有可能有效，并给出科学依据！"

---

继续下一个阶段的spec吗？我可以详细规划：

- **阶段B**: 研究实用增强（3-5天）
- **阶段C**: 技术深化（2-4周）
- **阶段D**: 产品化战略（2-3月）

需要我继续写吗？