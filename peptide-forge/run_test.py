"""
Simple test script to verify installation and basic functionality.

Run with: python run_test.py
"""

import sys
from pathlib import Path

print("=" * 60)
print("PeptideForge 功能测试")
print("=" * 60)

# Test imports
print("\n1. 测试模块导入...")
try:
    from core.generator import PeptideGenerator
    from core.predictor import PropertyPredictor
    from core.scorer import PeptideScorer
    from models.peptide import PeptideSequence
    from models.config import AppConfig
    from utils.amino_acids import AMINO_ACIDS, is_valid_sequence
    from utils.validators import validate_sequence_input
    print("✅ 所有模块导入成功")
except Exception as e:
    print(f"❌ 模块导入失败: {str(e)}")
    sys.exit(1)

# Test sequence validation
print("\n2. 测试序列验证...")
test_sequences = [
    ("ALAKAA", True),
    ("ALAKAA123", False),
    ("", False),
    ("YGRKKRRQRRR", True)
]

for seq, should_be_valid in test_sequences:
    is_valid, error = validate_sequence_input(seq)
    if is_valid == should_be_valid:
        print(f"✅ '{seq}': {is_valid}")
    else:
        print(f"❌ '{seq}': 预期 {should_be_valid}, 实际 {is_valid}")

# Test generator
print("\n3. 测试序列生成器...")
try:
    generator = PeptideGenerator(seed=42)
    
    # Test template mutation
    peptides = generator.generate_from_template(
        template="ALAKAA",
        num_candidates=10,
        mutation_rate=0.3
    )
    print(f"✅ 模板突变生成: {len(peptides)} 条序列")
    print(f"   示例: {peptides[0].sequence}")
    
    # Test random generation
    peptides = generator.generate_random(
        length=10,
        num_sequences=5
    )
    print(f"✅ 随机生成: {len(peptides)} 条序列")
    print(f"   示例: {peptides[0].sequence}")
    
except Exception as e:
    print(f"❌ 生成器测试失败: {str(e)}")
    import traceback
    traceback.print_exc()

# Test predictor
print("\n4. 测试性质预测器...")
try:
    predictor = PropertyPredictor()
    
    test_seq = "ALAKAAK"
    properties = predictor.predict_all_properties(test_seq)
    
    print(f"✅ 序列 '{test_seq}' 的性质:")
    print(f"   - 分子量: {properties.get('molecular_weight', 0):.2f} Da")
    print(f"   - 净电荷: {properties.get('charge', 0):.2f}")
    print(f"   - 疏水性: {properties.get('hydrophobicity', 0):.3f}")
    print(f"   - 稳定性指数: {properties.get('instability_index', 0):.2f}")
    
    # Test solubility prediction
    sol = predictor.predict_solubility(test_seq)
    print(f"   - 溶解度: {sol['prediction']} ({sol['solubility_score']:.1f}/100)")
    
except Exception as e:
    print(f"❌ 预测器测试失败: {str(e)}")
    import traceback
    traceback.print_exc()

# Test scorer
print("\n5. 测试评分系统...")
try:
    scorer = PeptideScorer()
    
    # Create some peptides with properties
    generator = PeptideGenerator(seed=42)
    predictor = PropertyPredictor()
    
    peptides = generator.generate_from_template("ALAKAA", 5)
    peptides = predictor.enrich_peptides_batch(peptides)
    
    # Score them
    ranked = scorer.rank_peptides(peptides, top_k=3)
    
    print(f"✅ 评分完成，Top 3:")
    for i, pep in enumerate(ranked):
        print(f"   {i+1}. {pep.sequence} - 分数: {pep.score:.2f}")
    
except Exception as e:
    print(f"❌ 评分器测试失败: {str(e)}")
    import traceback
    traceback.print_exc()

# Test config
print("\n6. 测试配置加载...")
try:
    config = AppConfig.from_yaml("config.yaml")
    print(f"✅ 配置加载成功")
    print(f"   - 默认候选数: {config.generation.default_num_candidates}")
    print(f"   - 突变率: {config.generation.mutation_rate}")
    print(f"   - 评分权重: {config.scoring.weights}")
    
except Exception as e:
    print(f"⚠️  配置文件加载失败（将使用默认配置）: {str(e)}")

# Summary
print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n如果所有测试都通过，可以运行:")
print("  streamlit run app.py")
print("\n开始使用 PeptideForge! 🧬")
print("=" * 60)
