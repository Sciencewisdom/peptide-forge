"""
数据库验证脚本
验证多肽数据库的完整性和质量
"""
import pandas as pd
from pathlib import Path
from typing import List, Dict, Tuple
import re

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'

# 标准氨基酸字母
STANDARD_AA = set('ACDEFGHIKLMNPQRSTVWY')


class DatabaseValidator:
    """数据库验证器"""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.df = None
        self.errors = []
        self.warnings = []
    
    def load_database(self) -> bool:
        """加载数据库"""
        try:
            self.df = pd.read_csv(self.db_path)
            print(f"✓ 成功加载数据库: {len(self.df)} 条记录")
            return True
        except Exception as e:
            self.errors.append(f"无法加载数据库: {e}")
            return False
    
    def validate_required_fields(self) -> bool:
        """验证必需字段"""
        print("\n检查必需字段...")
        
        required_fields = [
            'peptide_id', 'sequence', 'name', 'type', 
            'source', 'activity', 'confidence'
        ]
        
        missing_fields = [f for f in required_fields if f not in self.df.columns]
        
        if missing_fields:
            self.errors.append(f"缺少必需字段: {missing_fields}")
            return False
        
        print(f"✓ 所有必需字段存在: {required_fields}")
        return True
    
    def validate_sequences(self) -> Tuple[int, int]:
        """
        验证序列合法性
        
        Returns:
            (有效序列数, 无效序列数)
        """
        print("\n检查序列合法性...")
        
        valid_count = 0
        invalid_count = 0
        
        for idx, row in self.df.iterrows():
            seq = str(row['sequence']).strip().upper()
            
            # 检查空序列
            if not seq or seq == 'nan':
                self.errors.append(f"行 {idx+2}: 序列为空")
                invalid_count += 1
                continue
            
            # 检查非法字符
            invalid_chars = set(seq) - STANDARD_AA
            if invalid_chars:
                self.warnings.append(
                    f"行 {idx+2} ({row['peptide_id']}): "
                    f"包含非标准氨基酸 {invalid_chars}"
                )
                invalid_count += 1
                continue
            
            # 检查长度
            if len(seq) < 3:
                self.warnings.append(
                    f"行 {idx+2} ({row['peptide_id']}): "
                    f"序列过短 (长度={len(seq)})"
                )
            elif len(seq) > 100:
                self.warnings.append(
                    f"行 {idx+2} ({row['peptide_id']}): "
                    f"序列过长 (长度={len(seq)})"
                )
            
            valid_count += 1
        
        print(f"✓ 有效序列: {valid_count}")
        if invalid_count > 0:
            print(f"✗ 无效序列: {invalid_count}")
        
        return valid_count, invalid_count
    
    def validate_data_types(self) -> bool:
        """验证数据类型"""
        print("\n检查数据类型...")
        
        # 检查peptide_id唯一性
        duplicate_ids = self.df[self.df.duplicated('peptide_id', keep=False)]
        if not duplicate_ids.empty:
            self.errors.append(
                f"发现重复的peptide_id: "
                f"{duplicate_ids['peptide_id'].tolist()}"
            )
        
        # 检查type字段
        valid_types = {'CPP', 'AMP', 'ACP', 'CPP-AMP', 'CPP-ACP', 'AMP-ACP', 'Unknown'}
        invalid_types = set(self.df['type'].unique()) - valid_types
        if invalid_types:
            self.warnings.append(f"发现未知类型: {invalid_types}")
        
        # 检查confidence字段
        valid_confidence = {'High', 'Medium', 'Low'}
        invalid_confidence = set(self.df['confidence'].unique()) - valid_confidence
        if invalid_confidence:
            self.warnings.append(f"发现无效置信度: {invalid_confidence}")
        
        print(f"✓ 数据类型检查完成")
        return len(self.errors) == 0
    
    def validate_business_logic(self):
        """验证业务逻辑"""
        print("\n检查业务逻辑...")
        
        # 统计各类型数量
        type_counts = self.df['type'].value_counts()
        print(f"  类型分布:")
        for pep_type, count in type_counts.items():
            print(f"    {pep_type}: {count}")
            
            # 警告如果某类型数量过少
            if count < 3 and pep_type in ['CPP', 'AMP', 'ACP']:
                self.warnings.append(
                    f"{pep_type}类型数量较少 ({count}条), "
                    f"建议至少5条以上"
                )
        
        # 检查高置信度数据
        high_conf = len(self.df[self.df['confidence'] == 'High'])
        print(f"  高置信度数据: {high_conf} 条")
        if high_conf < 10:
            self.warnings.append(
                f"高置信度数据较少 ({high_conf}条), "
                f"建议至少10条以上"
            )
        
        # 检查文献引用
        with_pmid = len(self.df[self.df['pmid'].notna() & (self.df['pmid'] != '')])
        print(f"  包含PMID的记录: {with_pmid} 条")
        
        print(f"✓ 业务逻辑检查完成")
    
    def generate_report(self, output_path: Path):
        """生成验证报告"""
        print("\n生成验证报告...")
        
        report = []
        report.append("="*70)
        report.append("数据库验证报告")
        report.append("="*70)
        report.append(f"\n数据库文件: {self.db_path}")
        report.append(f"总记录数: {len(self.df)}")
        
        # 错误
        report.append(f"\n错误数量: {len(self.errors)}")
        if self.errors:
            for error in self.errors:
                report.append(f"  ✗ {error}")
        else:
            report.append("  ✓ 无错误")
        
        # 警告
        report.append(f"\n警告数量: {len(self.warnings)}")
        if self.warnings:
            for warning in self.warnings[:10]:  # 只显示前10个
                report.append(f"  ⚠ {warning}")
            if len(self.warnings) > 10:
                report.append(f"  ... 还有 {len(self.warnings)-10} 个警告")
        else:
            report.append("  ✓ 无警告")
        
        # 统计
        report.append("\n数据统计:")
        report.append(f"  序列长度范围: {self.df['sequence'].apply(len).min()} - {self.df['sequence'].apply(len).max()}")
        report.append(f"  平均长度: {self.df['sequence'].apply(len).mean():.1f}")
        report.append(f"\n  类型分布:")
        for pep_type, count in self.df['type'].value_counts().items():
            report.append(f"    {pep_type}: {count}")
        report.append(f"\n  置信度分布:")
        for conf, count in self.df['confidence'].value_counts().items():
            report.append(f"    {conf}: {count}")
        
        report.append("\n" + "="*70)
        
        # 判断总体状态
        if len(self.errors) == 0:
            report.append("✓ 数据库验证通过!")
        else:
            report.append("✗ 数据库存在错误,需要修复")
        
        report.append("="*70)
        
        # 输出到文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        
        # 同时打印到控制台
        print('\n'.join(report))
    
    def run_validation(self) -> bool:
        """运行完整验证"""
        if not self.load_database():
            return False
        
        # 运行所有验证
        self.validate_required_fields()
        self.validate_sequences()
        self.validate_data_types()
        self.validate_business_logic()
        
        # 生成报告
        report_path = self.db_path.parent / 'validation_report.txt'
        self.generate_report(report_path)
        
        return len(self.errors) == 0


def main():
    """主函数"""
    print("="*70)
    print("PeptideForge v2.0 - 数据库验证")
    print("="*70)
    
    db_path = DATA_DIR / 'peptide_database.csv'
    
    if not db_path.exists():
        print(f"\n✗ 数据库文件不存在: {db_path}")
        print("  请先运行: python scripts/fetch_peptide_database.py")
        return False
    
    validator = DatabaseValidator(db_path)
    success = validator.run_validation()
    
    if success:
        print("\n✓ 验证成功! 数据库可以使用")
    else:
        print("\n✗ 验证失败! 请检查报告并修复错误")
    
    return success


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
