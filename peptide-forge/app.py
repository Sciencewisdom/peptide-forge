"""
PeptideForge - AI-powered Peptide Design Platform
Main Streamlit application.

Usage:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import yaml
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import core modules
from core.generator import PeptideGenerator
from core.predictor import PropertyPredictor
from core.scorer import PeptideScorer
from core.similarity import SimilaritySearcher
from core.structure import StructurePredictor
from core.constraints import ConstraintPresets, ConstraintValidator
from core.activity_predictor import ActivityPredictor
from core.clustering import SequenceClusterer
try:
    from core.structure_3d import Structure3DPredictor, visualize_structure_streamlit
except ImportError:
    Structure3DPredictor = None
from models.config import AppConfig
from utils.visualization import (
    plot_property_radar,
    plot_property_distribution,
    plot_scatter_2d,
    plot_score_comparison,
    plot_correlation_heatmap,
    plot_amino_acid_composition,
    plot_helical_wheel,
    plot_alignment_comparison
)
from utils.validators import validate_sequence_input, validate_candidates_count


# Page configuration
st.set_page_config(
    page_title="PeptideForge - AI多肽设计",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def load_config() -> AppConfig:
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent / "config.yaml"
    try:
        return AppConfig.from_yaml(str(config_path))
    except Exception as e:
        st.warning(f"无法加载配置文件，使用默认配置: {str(e)}")
        return AppConfig()


def init_session_state():
    """Initialize Streamlit session state variables"""
    if 'generated_peptides' not in st.session_state:
        st.session_state.generated_peptides = []
    if 'selected_peptide_idx' not in st.session_state:
        st.session_state.selected_peptide_idx = None
    if 'config' not in st.session_state:
        st.session_state.config = load_config()
    
    # Initialize v2.0 modules
    if 'activity_predictor' not in st.session_state:
        st.session_state.activity_predictor = ActivityPredictor()
    if 'clusterer' not in st.session_state:
        st.session_state.clusterer = SequenceClusterer()
    if 'structure_3d_predictor' not in st.session_state and Structure3DPredictor:
        st.session_state.structure_3d_predictor = Structure3DPredictor()


def render_sidebar() -> dict:
    """
    Render sidebar with input controls.
    
    Returns:
        Dictionary of user inputs
    """
    st.sidebar.title("⚙️ 设计参数")
    
    # Input method selection
    input_method = st.sidebar.radio(
        "输入方式",
        ["模板序列突变", "随机生成", "靶向设计"],
        help="选择序列生成方法"
    )
    
    inputs = {'method': input_method}
    
    if input_method == "模板序列突变":
        st.sidebar.subheader("模板设置")
        
        # Multiple template support
        template_mode = st.sidebar.radio(
            "输入方式",
            ["单个模板", "多个模板"],
            help="选择单个或多个模板进行批量生成"
        )
        
        if template_mode == "单个模板":
            # Template input
            template = st.sidebar.text_area(
                "模板序列",
                value="YGRKKRRQRRR",
                height=100,
                help="输入模板多肽序列（单字母代码）"
            )
            inputs['template'] = template.strip().upper()
            inputs['template_mode'] = 'single'
        else:
            # Multiple templates
            templates_text = st.sidebar.text_area(
                "模板序列（每行一个）",
                value="YGRKKRRQRRR\nRRRRRRRR\nKLALKLALKALKAALKLA",
                height=150,
                help="每行输入一个序列，最多10个模板"
            )
            templates = [t.strip().upper() for t in templates_text.split('\n') if t.strip()]
            inputs['templates'] = templates
            inputs['template_mode'] = 'multiple'
            st.sidebar.info(f"📊 共 {len(templates)} 个模板序列")
        
        # Number of candidates
        num_candidates = st.sidebar.slider(
            "候选数量",
            min_value=10,
            max_value=500,
            value=100,
            step=10,
            help="生成的候选序列数量（多模板时为总数）"
        )
        inputs['num_candidates'] = num_candidates
        
        # Mutation rate
        mutation_rate = st.sidebar.slider(
            "突变率",
            min_value=0.1,
            max_value=0.9,
            value=0.3,
            step=0.05,
            help="每个位置发生突变的概率"
        )
        inputs['mutation_rate'] = mutation_rate
        
        # Max mutations
        max_mutations = st.sidebar.slider(
            "最大突变数",
            min_value=1,
            max_value=10,
            value=3,
            help="每条序列最多突变的位点数"
        )
        inputs['max_mutations'] = max_mutations
    
    elif input_method == "随机生成":
        st.sidebar.subheader("随机生成设置")
        
        # Sequence length
        length = st.sidebar.slider(
            "序列长度",
            min_value=5,
            max_value=50,
            value=15,
            help="生成序列的长度"
        )
        inputs['length'] = length
        
        # Number of sequences
        num_sequences = st.sidebar.slider(
            "生成数量",
            min_value=10,
            max_value=500,
            value=100,
            step=10
        )
        inputs['num_sequences'] = num_sequences
    
    elif input_method == "靶向设计":
        st.sidebar.subheader("靶向设计设置")
        
        # Target property
        target_property = st.sidebar.selectbox(
            "目标性质",
            ["charge", "hydrophobicity"],
            help="选择要优化的性质"
        )
        inputs['target_property'] = target_property
        
        # Target value
        if target_property == "charge":
            target_value = st.sidebar.slider(
                "目标电荷",
                min_value=-5.0,
                max_value=10.0,
                value=5.0,
                step=0.5,
                help="目标净电荷值"
            )
        else:
            target_value = st.sidebar.slider(
                "目标疏水性",
                min_value=-2.0,
                max_value=2.0,
                value=0.0,
                step=0.1,
                help="目标疏水性值"
            )
        inputs['target_value'] = target_value
        
        # Sequence length
        length = st.sidebar.slider(
            "序列长度",
            min_value=5,
            max_value=50,
            value=15
        )
        inputs['length'] = length
        
        # Number of sequences
        num_sequences = st.sidebar.slider(
            "生成数量",
            min_value=10,
            max_value=500,
            value=100,
            step=10
        )
        inputs['num_sequences'] = num_sequences
    
    # v2.0: 约束系统
    st.sidebar.markdown("---")
    st.sidebar.subheader("⚙️ 氨基酸约束")
    
    use_constraints = st.sidebar.checkbox("启用约束", value=False, help="应用氨基酸组成约束")
    
    if use_constraints:
        constraint_preset = st.sidebar.selectbox(
            "约束模板",
            options=[
                "CPP - 标准",
                "CPP - 高效率",
                "AMP - 标准",
                "AMP - 高选择性",
                "ACP - 选择性"
            ],
            help="选择适合您应用的预设约束条件"
        )
        
        # 映射到实际的约束对象
        if constraint_preset == "CPP - 标准":
            inputs['constraints'] = ConstraintPresets.cpp_standard()
        elif constraint_preset == "CPP - 高效率":
            inputs['constraints'] = ConstraintPresets.cpp_high_efficiency()
        elif constraint_preset == "AMP - 标准":
            inputs['constraints'] = ConstraintPresets.amp_standard()
        elif constraint_preset == "AMP - 高选择性":
            inputs['constraints'] = ConstraintPresets.amp_high_selectivity()
        elif constraint_preset == "ACP - 选择性":
            inputs['constraints'] = ConstraintPresets.acp_selective()
        
        # 显示约束摘要
        with st.sidebar.expander("📋 查看约束详情", expanded=False):
            st.code(str(inputs.get('constraints', '')))
    else:
        inputs['constraints'] = None
    
    # Common filtering options
    st.sidebar.markdown("---")
    st.sidebar.subheader("筛选条件")
    
    # Show advanced filters
    show_advanced = st.sidebar.checkbox("显示高级筛选", value=False)
    
    inputs['requirements'] = {}
    
    if show_advanced:
        min_length = st.sidebar.number_input(
            "最小长度",
            min_value=1,
            max_value=100,
            value=5,
            help="筛选最小序列长度"
        )
        inputs['requirements']['min_length'] = min_length
        
        max_length = st.sidebar.number_input(
            "最大长度",
            min_value=1,
            max_value=100,
            value=50,
            help="筛选最大序列长度"
        )
        inputs['requirements']['max_length'] = max_length
        
        max_mw = st.sidebar.number_input(
            "最大分子量 (Da)",
            min_value=100,
            max_value=5000,
            value=3000,
            help="筛选最大分子量"
        )
        inputs['requirements']['max_molecular_weight'] = max_mw
    
    return inputs


def generate_peptides(user_inputs: dict):
    """
    Generate peptides based on user inputs.
    
    Updates st.session_state.generated_peptides
    """
    method = user_inputs['method']
    
    try:
        with st.spinner(f"正在{method}..."):
            # Initialize components
            generator = PeptideGenerator(seed=42)
            predictor = PropertyPredictor()
            scorer = PeptideScorer()
            
            # Generate sequences
            if method == "模板序列突变":
                template_mode = user_inputs.get('template_mode', 'single')
                
                if template_mode == 'single':
                    # Single template
                    template = user_inputs['template']
                    is_valid, error_msg = validate_sequence_input(template)
                    if not is_valid:
                        st.error(f"❌ 模板序列无效: {error_msg}")
                        return
                    
                    peptides = generator.generate_from_template(
                        template=template,
                        num_candidates=user_inputs['num_candidates'],
                        mutation_rate=user_inputs['mutation_rate'],
                        max_mutations=user_inputs['max_mutations']
                    )
                else:
                    # Multiple templates
                    templates = user_inputs.get('templates', [])
                    if not templates:
                        st.error("❌ 请至少输入一个模板序列")
                        return
                    
                    # Validate all templates
                    for i, template in enumerate(templates, 1):
                        is_valid, error_msg = validate_sequence_input(template)
                        if not is_valid:
                            st.error(f"❌ 模板 #{i} 无效: {error_msg}")
                            return
                    
                    # Generate from multiple templates
                    peptides = generator.generate_from_multiple_templates(
                        templates=templates,
                        num_candidates_per_template=user_inputs['num_candidates'] // len(templates),
                        mutation_rate=user_inputs['mutation_rate'],
                        max_mutations=user_inputs['max_mutations']
                    )
                    
                    # Mark source template
                    # (generator already does this)
            
            elif method == "随机生成":
                peptides = generator.generate_random(
                    length=user_inputs['length'],
                    num_sequences=user_inputs['num_sequences']
                )
            
            elif method == "靶向设计":
                peptides = generator.generate_focused(
                    target_property=user_inputs['target_property'],
                    target_value=user_inputs['target_value'],
                    length=user_inputs['length'],
                    num_sequences=user_inputs['num_sequences']
                )
            
            else:
                st.error("未知的生成方法")
                return
            
            if not peptides:
                st.warning("未生成任何序列")
                return
            
            # Predict properties
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("正在预测性质...")
            peptides = predictor.enrich_peptides_batch(peptides)
            progress_bar.progress(50)
            
            # Score and rank
            status_text.text("正在评分和排序...")
            requirements = user_inputs.get('requirements', {})
            if requirements:
                peptides = scorer.score_and_rank_batch(
                    peptides,
                    requirements=requirements
                )
            else:
                peptides = scorer.score_and_rank_batch(peptides)
            
            progress_bar.progress(100)
            status_text.text("完成！")
            
            # Store in session state
            st.session_state.generated_peptides = peptides
            
            st.success(f"✅ 成功生成 {len(peptides)} 条候选序列")
    
    except Exception as e:
        st.error(f"❌ 生成失败: {str(e)}")
        import traceback
        st.code(traceback.format_exc())


def render_design_tab(user_inputs: dict):
    """
    Render peptide design tab.
    """
    st.subheader("🎯 序列设计")
    
    # Display input summary
    col1, col2 = st.columns([2, 1])
    
    with col1:
        method = user_inputs['method']
        if method == "模板序列突变":
            template_mode = user_inputs.get('template_mode', 'single')
            if template_mode == 'single':
                st.info(f"""
                📋 **设计参数:**
                - 方法: 模板序列突变
                - 模板: `{user_inputs.get('template', '')}`
                - 候选数量: {user_inputs.get('num_candidates', 0)}
                - 突变率: {user_inputs.get('mutation_rate', 0):.2f}
                - 最大突变数: {user_inputs.get('max_mutations', 0)}
                """)
            else:
                templates = user_inputs.get('templates', [])
                st.info(f"""
                📋 **设计参数:**
                - 方法: 批量模板突变
                - 模板数量: {len(templates)}
                - 总候选数量: {user_inputs.get('num_candidates', 0)}
                - 突变率: {user_inputs.get('mutation_rate', 0):.2f}
                - 最大突变数: {user_inputs.get('max_mutations', 0)}
                """)
                with st.expander("查看所有模板"):
                    for i, t in enumerate(templates, 1):
                        st.code(f"#{i}: {t}")
        elif method == "随机生成":
            st.info(f"""
            📋 **设计参数:**
            - 方法: 随机生成
            - 序列长度: {user_inputs.get('length', 0)}
            - 生成数量: {user_inputs.get('num_sequences', 0)}
            """)
        else:
            st.info(f"""
            📋 **设计参数:**
            - 方法: 靶向设计
            - 目标性质: {user_inputs.get('target_property', '')}
            - 目标值: {user_inputs.get('target_value', 0)}
            - 序列长度: {user_inputs.get('length', 0)}
            - 生成数量: {user_inputs.get('num_sequences', 0)}
            """)
    
    with col2:
        if st.button("🚀 开始生成", type="primary", use_container_width=True):
            generate_peptides(user_inputs)
        
        if st.session_state.generated_peptides:
            if st.button("🗑️ 清空结果", use_container_width=True):
                st.session_state.generated_peptides = []
                st.session_state.selected_peptide_idx = None
                st.rerun()
    
    # Display results
    if st.session_state.generated_peptides:
        st.markdown("---")
        st.subheader("📊 生成结果")
        
        peptides = st.session_state.generated_peptides
        
        # Create dataframe
        data = []
        for i, pep in enumerate(peptides):
            row = {
                '序号': i + 1,
                '序列': pep.sequence,
                '长度': len(pep.sequence),
                '总分': round(pep.score, 2),
                '分子量': round(pep.properties.get('molecular_weight', 0), 1),
                '电荷': round(pep.properties.get('charge', 0), 2),
                '疏水性': round(pep.properties.get('hydrophobicity', 0), 2),
                '稳定性指数': round(pep.properties.get('instability_index', 0), 1)
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        
        # Display table with selection
        st.dataframe(
            df,
            use_container_width=True,
            height=400
        )
        
        # Download button
        csv = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 下载CSV",
            data=csv,
            file_name="peptide_candidates.csv",
            mime="text/csv"
        )
    
    else:
        st.info("👆 点击'开始生成'按钮开始设计多肽序列")


def render_analysis_tab():
    """
    Render analysis tab with visualizations.
    """
    st.subheader("📈 结果分析")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    peptides = st.session_state.generated_peptides
    peptides_data = [p.to_dict() for p in peptides]
    
    # Summary statistics
    st.markdown("### 📊 统计摘要")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("总候选数", len(peptides))
    
    with col2:
        avg_score = sum(p.score for p in peptides) / len(peptides)
        st.metric("平均得分", f"{avg_score:.1f}")
    
    with col3:
        avg_length = sum(len(p.sequence) for p in peptides) / len(peptides)
        st.metric("平均长度", f"{avg_length:.1f}")
    
    with col4:
        max_score = max(p.score for p in peptides)
        st.metric("最高得分", f"{max_score:.1f}")
    
    st.markdown("---")
    
    # Visualizations
    tab1, tab2, tab3 = st.tabs(["📊 分布图", "🎯 散点图", "🔗 相关性"])
    
    with tab1:
        st.markdown("### 性质分布")
        
        col1, col2 = st.columns(2)
        
        with col1:
            property_name = st.selectbox(
                "选择性质",
                ['score', 'molecular_weight', 'charge', 'hydrophobicity', 
                 'instability_index', 'aliphatic_index']
            )
        
        with col2:
            st.write("")  # Spacing
        
        # Plot distribution
        fig = plot_property_distribution(peptides_data, property_name)
        st.pyplot(fig)
        
        # Top candidates comparison
        st.markdown("### 🏆 Top 10 候选序列")
        fig = plot_score_comparison(peptides_data, top_n=10)
        st.pyplot(fig)
    
    with tab2:
        st.markdown("### 性质散点图")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            x_prop = st.selectbox(
                "X轴",
                ['charge', 'hydrophobicity', 'molecular_weight', 
                 'instability_index', 'aliphatic_index'],
                index=0
            )
        
        with col2:
            y_prop = st.selectbox(
                "Y轴",
                ['molecular_weight', 'instability_index', 'score',
                 'hydrophobicity', 'charge'],
                index=0
            )
        
        with col3:
            color_prop = st.selectbox(
                "颜色编码",
                ['score', 'length', 'charge', 'hydrophobicity', '无'],
                index=0
            )
        
        color = None if color_prop == '无' else color_prop
        fig = plot_scatter_2d(peptides_data, x_prop, y_prop, color)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("### 性质相关性矩阵")
        fig = plot_correlation_heatmap(peptides_data)
        st.pyplot(fig)


def render_details_tab():
    """
    Render peptide details tab.
    """
    st.subheader("🔬 序列详情")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    peptides = st.session_state.generated_peptides
    
    # Select peptide
    peptide_options = [f"#{i+1}: {p.sequence[:20]}... (分数: {p.score:.1f})" 
                       for i, p in enumerate(peptides[:50])]  # Limit to top 50
    
    selected = st.selectbox(
        "选择序列查看详情",
        range(min(50, len(peptides))),
        format_func=lambda x: peptide_options[x]
    )
    
    peptide = peptides[selected]
    
    st.markdown("---")
    
    # Display details
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 序列信息")
        st.code(peptide.sequence, language=None)
        
        st.markdown(f"""
        - **长度**: {len(peptide.sequence)} 个氨基酸
        - **分子式**: 需要计算
        - **FASTA格式**:
        """)
        st.code(peptide.to_fasta(), language=None)
    
    with col2:
        st.markdown("### 评分信息")
        
        # Get score breakdown
        scorer = PeptideScorer()
        breakdown = scorer.get_score_breakdown(peptide)
        
        # Create radar chart
        radar_data = {
            '溶解度': breakdown['solubility'],
            '稳定性': breakdown['stability'],
            '可合成性': breakdown['synthesizability'],
            '新颖性': breakdown['novelty']
        }
        fig = plot_property_radar(radar_data, normalized=False, 
                                  title="多维评分雷达图")
        st.plotly_chart(fig, use_container_width=True)
    
    # Properties table
    st.markdown("### 📋 理化性质")
    
    props_df = pd.DataFrame([
        {"性质": "分子量 (Da)", "值": f"{peptide.properties.get('molecular_weight', 0):.2f}"},
        {"性质": "净电荷 (pH 7.4)", "值": f"{peptide.properties.get('charge', 0):.2f}"},
        {"性质": "等电点 (pI)", "值": f"{peptide.properties.get('isoelectric_point', 0):.2f}"},
        {"性质": "疏水性", "值": f"{peptide.properties.get('hydrophobicity', 0):.3f}"},
        {"性质": "不稳定性指数", "值": f"{peptide.properties.get('instability_index', 0):.2f}"},
        {"性质": "脂肪族指数", "值": f"{peptide.properties.get('aliphatic_index', 0):.2f}"},
        {"性质": "芳香性", "值": f"{peptide.properties.get('aromaticity', 0):.3f}"},
        {"性质": "Boman指数", "值": f"{peptide.properties.get('boman_index', 0):.2f}"}
    ])
    
    st.table(props_df)
    
    # Amino acid composition
    st.markdown("### 🧬 氨基酸组成")
    fig = plot_amino_acid_composition(peptide.sequence)
    st.pyplot(fig)
    
    # === NEW: Similarity Search ===
    st.markdown("---")
    st.markdown("### 🔍 相似已知活性肽")
    
    if peptide.similar_peptides is None:
        if st.button("🔎 查找相似序列", key=f"search_similar_{selected}"):
            with st.spinner("正在搜索数据库..."):
                from core.similarity import SimilaritySearcher
                from pathlib import Path
                
                db_path = Path(__file__).parent / "data" / "known_peptides.csv"
                searcher = SimilaritySearcher(str(db_path))
                peptide.similar_peptides = searcher.find_similar(
                    peptide.sequence,
                    top_k=3,
                    min_identity=0.3
                )
                st.rerun()
    else:
        if len(peptide.similar_peptides) == 0:
            st.info("🔍 未找到相似度>30%的已知活性肽")
        else:
            for i, match in enumerate(peptide.similar_peptides, 1):
                with st.expander(
                    f"#{i} {match.name} ({match.peptide_type}) - "
                    f"一致性: {match.identity*100:.1f}%, 相似度: {match.similarity*100:.1f}%",
                    expanded=(i == 1)
                ):
                    col_a, col_b = st.columns([3, 2])
                    
                    with col_a:
                        st.markdown(f"**序列**: `{match.sequence}`")
                        st.markdown(f"**类型**: {match.peptide_type}")
                        st.markdown(f"**活性**: {match.activity}")
                        st.markdown(f"**文献**: {match.reference}")
                        
                        # Alignment visualization
                        from utils.visualization import plot_alignment_comparison
                        align_fig = plot_alignment_comparison(
                            peptide.sequence,
                            match.sequence,
                            name1="生成序列",
                            name2=match.name
                        )
                        st.plotly_chart(align_fig, use_container_width=True)
                    
                    with col_b:
                        st.metric("序列一致性", f"{match.identity*100:.1f}%")
                        st.metric("BLOSUM相似度", f"{match.similarity*100:.1f}%")
                        st.metric("比对得分", f"{match.alignment_score:.1f}")
    
    # === NEW: Secondary Structure Prediction ===
    st.markdown("---")
    st.markdown("### 🧬 二级结构预测")
    
    if peptide.secondary_structure is None:
        if st.button("🔬 预测二级结构", key=f"predict_structure_{selected}"):
            with st.spinner("正在预测结构..."):
                from core.structure import StructurePredictor
                
                struct_predictor = StructurePredictor()
                peptide.secondary_structure = struct_predictor.predict(peptide.sequence)
                st.rerun()
    else:
        struct = peptide.secondary_structure
        
        # Structure composition
        col_s1, col_s2, col_s3 = st.columns(3)
        col_s1.metric("α螺旋", f"{struct.helix_percentage*100:.1f}%")
        col_s2.metric("β折叠", f"{struct.sheet_percentage*100:.1f}%")
        col_s3.metric("无规卷曲", f"{struct.coil_percentage*100:.1f}%")
        
        # Amphipathicity
        col_s4, col_s5 = st.columns(2)
        col_s4.metric("两亲性评分", f"{struct.amphipathicity:.3f}")
        col_s5.metric("螺旋矩", f"{struct.helical_moment:.3f}")
        
        # Helix description
        from core.structure import StructurePredictor as SP
        helix_desc = SP().get_helix_type_description(struct.amphipathicity)
        st.info(f"**两亲性特征**: {helix_desc}")
        
        # Display helix regions
        if struct.helix_positions:
            st.markdown("**螺旋区域**:")
            for i, (start, end) in enumerate(struct.helix_positions, 1):
                helix_seq = peptide.sequence[start:end]
                st.code(f"#{i}: 位置 {start+1}-{end} ({end-start} aa) → {helix_seq}")
                
                # Helical wheel diagram for each helix
                if end - start >= 4:  # Only show wheel for helices with 4+ residues
                    from utils.visualization import plot_helical_wheel
                    wheel_fig = plot_helical_wheel(
                        peptide.sequence,
                        start=start,
                        end=end,
                        title=f"螺旋 #{i} 轮图 (残基 {start+1}-{end})"
                    )
                    st.plotly_chart(wheel_fig, use_container_width=True)
        else:
            st.info("未检测到明显的螺旋结构")
    
    # Predictions
    st.markdown("---")
    st.markdown("### 🎯 功能预测")
    
    predictor = PropertyPredictor()
    
    col1, col2 = st.columns(2)
    
    with col1:
        solubility = predictor.predict_solubility(peptide.sequence)
        st.info(f"""
        **溶解度预测**: {solubility['prediction']}
        - 分数: {solubility['solubility_score']:.1f}/100
        - pH 7.4电荷: {solubility['charge_at_ph7']:.2f}
        - 疏水性: {solubility['hydrophobicity']:.3f}
        """)
        
        cpp = predictor.predict_cell_penetration(peptide.sequence)
        st.info(f"""
        **细胞穿透能力**: {cpp['prediction']}
        - 分数: {cpp['cpp_score']:.1f}/100
        - 净电荷: {cpp['charge']:.2f}
        - 疏水残基比例: {cpp['hydrophobic_ratio']:.2%}
        """)
    
    with col2:
        stability = predictor.predict_stability(peptide.sequence)
        st.info(f"""
        **稳定性预测**: {stability['prediction']}
        - 分数: {stability['stability_score']:.1f}/100
        - 不稳定性指数: {stability['instability_index']:.2f}
        - 脂肪族指数: {stability['aliphatic_index']:.2f}
        """)
        
        synthesis = predictor.predict_synthesis_difficulty(peptide.sequence)
        st.info(f"""
        **合成难度**: {100 - synthesis['synthesizability_score']:.1f}/100
        - 长度: {synthesis['length']} aa
        - 聚集风险: {synthesis['aggregation_risk']}
        - 问题残基: {len(synthesis['problematic_residues'])}
        """)


def render_export_tab():
    """
    Render data export tab.
    """
    st.subheader("💾 数据导出")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    peptides = st.session_state.generated_peptides
    
    st.markdown("### 选择导出格式")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 📊 CSV格式")
        st.write("包含所有性质的表格数据")
        
        # Prepare CSV data
        data = [p.to_dict() for p in peptides]
        df = pd.DataFrame(data)
        csv = df.to_csv(index=False).encode('utf-8-sig')
        
        st.download_button(
            label="下载CSV",
            data=csv,
            file_name="peptides_full.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        st.markdown("#### 🧬 FASTA格式")
        st.write("标准FASTA序列格式")
        
        # Prepare FASTA data
        fasta_content = ""
        for i, pep in enumerate(peptides):
            fasta_content += pep.to_fasta(name=f"peptide_{i+1}_score_{pep.score:.1f}")
        
        st.download_button(
            label="下载FASTA",
            data=fasta_content.encode('utf-8'),
            file_name="peptides.fasta",
            mime="text/plain",
            use_container_width=True
        )
    
    with col3:
        st.markdown("#### 📋 仅序列")
        st.write("纯序列列表（每行一条）")
        
        # Prepare sequence list
        seq_list = "\n".join([p.sequence for p in peptides])
        
        st.download_button(
            label="下载序列",
            data=seq_list.encode('utf-8'),
            file_name="peptides_sequences.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    # Preview
    st.markdown("---")
    st.markdown("### 📄 数据预览")
    
    preview_format = st.radio(
        "选择预览格式",
        ["CSV", "FASTA", "序列列表"],
        horizontal=True
    )
    
    if preview_format == "CSV":
        st.dataframe(df.head(10), use_container_width=True)
    elif preview_format == "FASTA":
        preview_fasta = "\n".join([pep.to_fasta(f"peptide_{i+1}") 
                                   for i, pep in enumerate(peptides[:5])])
        st.code(preview_fasta, language=None)
    else:
        preview_seq = "\n".join([pep.sequence for pep in peptides[:10]])
        st.code(preview_seq, language=None)


def main():
    """Main application entry point"""
    # Initialize
    init_session_state()
    
    # Render sidebar
    user_inputs = render_sidebar()
    
    # Header
    st.title("🧬 PeptideForge - AI多肽设计平台")
    st.markdown("""
    基于生物计算和智能算法的多肽药物序列设计与性质预测平台
    """)
    st.markdown("---")
    
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 序列设计",
        "📊 结果分析",
        "🔬 序列详情",
        "💾 数据导出"
    ])
    
    with tab1:
        render_design_tab(user_inputs)
    
    with tab2:
        render_analysis_tab()
    
    with tab3:
        render_details_tab()
    
    with tab4:
        render_export_tab()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🧬 PeptideForge v1.0 | 
        基于Streamlit构建 | 
        使用peptides库进行性质计算
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
