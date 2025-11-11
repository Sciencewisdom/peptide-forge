"""
v2.0 功能测试脚本
测试所有新增功能
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_database():
    """测试数据库"""
    print("\n" + "="*70)
    print("测试1: 数据库")
    print("="*70)
    
    import pandas as pd
    db_path = project_root / 'data' / 'peptide_database.csv'
    
    if not db_path.exists():
        print("✗ 数据库文件不存在")
        return False
    
    df = pd.read_csv(db_path)
    print(f"✓ 数据库加载成功: {len(df)} 条记录")
    print(f"  类型分布: {dict(df['type'].value_counts())}")
    return True


def test_constraints():
    """测试约束系统"""
    print("\n" + "="*70)
    print("测试2: 约束系统")
    print("="*70)
    
    from core.constraints import ConstraintPresets, ConstraintValidator
    
    # CPP约束
    constraints = ConstraintPresets.cpp_standard()
    validator = ConstraintValidator(constraints)
    
    # 测试TAT (应该通过)
    is_valid, violations = validator.validate("YGRKKRRQRRR")
    
    if is_valid:
        print("✓ TAT序列通过CPP约束验证")
        return True
    else:
        print(f"✗ TAT序列未通过: {violations}")
        return False


def test_activity_prediction():
    """测试活性预测"""
    print("\n" + "="*70)
    print("测试3: 活性预测")
    print("="*70)
    
    from core.activity_predictor import ActivityPredictor
    
    predictor = ActivityPredictor()
    
    # 预测TAT的CPP活性
    tat_seq = "YGRKKRRQRRR"
    cpp_score = predictor.predict_cpp(tat_seq)
    
    print(f"  TAT序列: {tat_seq}")
    print(f"  CPP评分: {cpp_score.score:.2f}")
    print(f"  评级: {cpp_score.category}")
    
    if cpp_score.category == 'High':
        print("✓ TAT获得高CPP评分")
        return True
    else:
        print("✗ TAT未获得高CPP评分")
        return False


def test_clustering():
    """测试聚类"""
    print("\n" + "="*70)
    print("测试4: 序列聚类")
    print("="*70)
    
    from core.clustering import SequenceClusterer
    
    clusterer = SequenceClusterer()
    
    test_seqs = [
        "YGRKKRRQRRR",
        "RRRRRRRR",
        "RQIKIWFQNRRMKWKK",
        "KETWWETWWTEWSQPKKKRKV",
        "KLAKLAKKLAKLAK",
    ]
    
    try:
        result = clusterer.cluster_sequences(test_seqs, n_clusters=3)
        print(f"✓ 聚类完成: {len(result['cluster_sizes'])} 个簇")
        
        for cluster_id, size in result['cluster_sizes'].items():
            print(f"  簇{cluster_id}: {size}条序列")
        
        return True
    except Exception as e:
        print(f"✗ 聚类失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "🧪" * 35)
    print("PeptideForge v2.0 功能测试")
    print("🧪" * 35)
    
    tests = [
        ("数据库", test_database),
        ("约束系统", test_constraints),
        ("活性预测", test_activity_prediction),
        ("序列聚类", test_clustering),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} 测试出错: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # 总结
    print("\n" + "="*70)
    print("测试总结")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status} - {name}")
    
    print(f"\n总计: {passed}/{total} 通过 ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
        return 0
    else:
        print(f"\n⚠️ {total-passed} 个测试失败")
        return 1


if __name__ == '__main__':
    exit_code = run_all_tests()
    sys.exit(exit_code)
