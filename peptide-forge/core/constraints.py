"""
氨基酸组成约束系统
用于限制生成序列的氨基酸组成
"""
from dataclasses import dataclass, field
from typing import List, Set, Dict, Optional, Tuple


@dataclass
class CompositionConstraints:
    """组成约束数据类"""
    
    # 禁止的氨基酸
    forbidden_aa: Set[str] = field(default_factory=set)
    
    # 必需的氨基酸 (至少包含一个)
    required_aa: Set[str] = field(default_factory=set)
    
    # 连续相同氨基酸的最大数量
    max_consecutive: int = 3
    
    # 组成比例限制 {氨基酸: (最小比例, 最大比例)}
    composition_limits: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    
    # 物理性质限制
    min_charge: Optional[float] = None
    max_charge: Optional[float] = None
    min_hydrophobicity: Optional[float] = None
    max_hydrophobicity: Optional[float] = None
    
    def __str__(self) -> str:
        """字符串表示"""
        parts = []
        if self.forbidden_aa:
            parts.append(f"禁止: {','.join(sorted(self.forbidden_aa))}")
        if self.required_aa:
            parts.append(f"必需: {','.join(sorted(self.required_aa))}")
        if self.max_consecutive < 10:
            parts.append(f"最大连续: {self.max_consecutive}")
        if self.composition_limits:
            parts.append(f"组成限制: {len(self.composition_limits)}项")
        return " | ".join(parts) if parts else "无约束"


class ConstraintPresets:
    """预设约束模板"""
    
    @staticmethod
    def cpp_standard() -> CompositionConstraints:
        """
        CPP标准约束
        基于文献: Kauffman et al., 2015
        """
        return CompositionConstraints(
            forbidden_aa={'C', 'M'},  # 避免氧化和二硫键问题
            required_aa={'R', 'K'},   # 需要正电荷
            max_consecutive=4,
            composition_limits={
                'R': (0.1, 0.6),  # Arg占10-60% (允许polyR)
                'K': (0.05, 0.5), # Lys占5-50%
            },
            min_charge=3.0,  # 至少+3电荷
        )
    
    @staticmethod
    def cpp_high_efficiency() -> CompositionConstraints:
        """
        CPP高效率约束
        更严格的电荷要求
        """
        return CompositionConstraints(
            forbidden_aa={'C', 'M', 'P'},
            required_aa={'R'},  # 必须有Arg
            max_consecutive=8,  # 允许polyR
            composition_limits={
                'R': (0.3, 0.8),  # Arg占30-80%
            },
            min_charge=5.0,  # 至少+5电荷
        )
    
    @staticmethod
    def amp_standard() -> CompositionConstraints:
        """
        AMP标准约束
        基于文献: Wang et al., 2016
        """
        return CompositionConstraints(
            forbidden_aa={'C'},  # 避免二硫键
            required_aa={'K', 'L', 'F', 'I', 'W'},  # 需要阳离子和疏水残基
            max_consecutive=3,
            composition_limits={
                'K': (0.15, 0.4),  # 阳离子15-40%
                'L': (0.05, 0.3),  # 疏水残基
                'F': (0.05, 0.2),
                'W': (0.02, 0.15),
            },
            min_charge=2.0,
            min_hydrophobicity=-0.5,
        )
    
    @staticmethod
    def amp_high_selectivity() -> CompositionConstraints:
        """
        AMP高选择性约束
        降低对哺乳动物细胞的毒性
        """
        return CompositionConstraints(
            forbidden_aa={'C', 'M'},
            required_aa={'K', 'L'},
            max_consecutive=2,  # 更严格
            composition_limits={
                'K': (0.2, 0.35),
                'L': (0.1, 0.25),
                'G': (0.05, 0.2),  # 增加柔性
            },
            min_charge=3.0,
            max_charge=8.0,
            min_hydrophobicity=-0.3,
            max_hydrophobicity=0.3,
        )
    
    @staticmethod
    def acp_selective() -> CompositionConstraints:
        """
        ACP选择性约束
        针对癌细胞膜的负电荷
        """
        return CompositionConstraints(
            forbidden_aa={'C'},
            required_aa={'K', 'R', 'L'},
            max_consecutive=4,
            composition_limits={
                'K': (0.2, 0.5),  # 高阳离子含量
                'R': (0.1, 0.3),
                'L': (0.1, 0.3),
                'A': (0.05, 0.25),
            },
            min_charge=4.0,  # 强阳离子
        )


class ConstraintValidator:
    """约束验证器"""
    
    def __init__(self, constraints: CompositionConstraints):
        self.constraints = constraints
    
    def validate(self, sequence: str) -> Tuple[bool, List[str]]:
        """
        验证序列是否满足约束
        
        Args:
            sequence: 氨基酸序列
        
        Returns:
            (是否有效, 违规列表)
        """
        violations = []
        
        # 1. 检查禁止的氨基酸
        if self.constraints.forbidden_aa:
            forbidden_found = set(sequence) & self.constraints.forbidden_aa
            if forbidden_found:
                violations.append(
                    f"包含禁止的氨基酸: {','.join(sorted(forbidden_found))}"
                )
        
        # 2. 检查必需的氨基酸
        if self.constraints.required_aa:
            missing = self.constraints.required_aa - set(sequence)
            if missing:
                violations.append(
                    f"缺少必需的氨基酸: {','.join(sorted(missing))}"
                )
        
        # 3. 检查连续相同氨基酸
        max_found = self._check_consecutive(sequence)
        if max_found > self.constraints.max_consecutive:
            violations.append(
                f"连续相同氨基酸过多 ({max_found} > {self.constraints.max_consecutive})"
            )
        
        # 4. 检查组成比例
        for aa, (min_ratio, max_ratio) in self.constraints.composition_limits.items():
            count = sequence.count(aa)
            ratio = count / len(sequence)
            
            if ratio < min_ratio:
                violations.append(
                    f"{aa}含量过低 ({ratio:.1%} < {min_ratio:.1%})"
                )
            elif ratio > max_ratio:
                violations.append(
                    f"{aa}含量过高 ({ratio:.1%} > {max_ratio:.1%})"
                )
        
        # 5. 检查电荷 (需要从peptides库计算)
        if self.constraints.min_charge is not None or self.constraints.max_charge is not None:
            try:
                from peptides import Peptide
                pep = Peptide(sequence)
                charge = pep.charge(pH=7.4)
                
                if self.constraints.min_charge is not None and charge < self.constraints.min_charge:
                    violations.append(
                        f"净电荷过低 ({charge:.1f} < {self.constraints.min_charge})"
                    )
                if self.constraints.max_charge is not None and charge > self.constraints.max_charge:
                    violations.append(
                        f"净电荷过高 ({charge:.1f} > {self.constraints.max_charge})"
                    )
            except:
                pass  # 如果peptides库不可用,跳过
        
        # 6. 检查疏水性
        if self.constraints.min_hydrophobicity is not None or self.constraints.max_hydrophobicity is not None:
            try:
                from peptides import Peptide
                pep = Peptide(sequence)
                hydro = pep.hydrophobicity(scale='KyteDoolittle')
                
                if self.constraints.min_hydrophobicity is not None and hydro < self.constraints.min_hydrophobicity:
                    violations.append(
                        f"疏水性过低 ({hydro:.2f} < {self.constraints.min_hydrophobicity})"
                    )
                if self.constraints.max_hydrophobicity is not None and hydro > self.constraints.max_hydrophobicity:
                    violations.append(
                        f"疏水性过高 ({hydro:.2f} > {self.constraints.max_hydrophobicity})"
                    )
            except:
                pass
        
        is_valid = len(violations) == 0
        return is_valid, violations
    
    def _check_consecutive(self, sequence: str) -> int:
        """检查最大连续相同氨基酸数量"""
        if not sequence:
            return 0
        
        max_count = 1
        current_count = 1
        
        for i in range(1, len(sequence)):
            if sequence[i] == sequence[i-1]:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 1
        
        return max_count
    
    def filter_sequences(self, sequences: List[str]) -> List[str]:
        """
        过滤序列列表,只保留满足约束的序列
        
        Args:
            sequences: 序列列表
        
        Returns:
            过滤后的序列列表
        """
        valid_sequences = []
        
        for seq in sequences:
            is_valid, _ = self.validate(seq)
            if is_valid:
                valid_sequences.append(seq)
        
        return valid_sequences


# 使用示例
if __name__ == '__main__':
    print("约束系统测试\n" + "="*60)
    
    # 创建CPP约束
    cpp_constraints = ConstraintPresets.cpp_standard()
    validator = ConstraintValidator(cpp_constraints)
    
    # 测试序列
    test_cases = [
        ("YGRKKRRQRRR", "TAT (经典CPP)"),
        ("RRRRRRRR", "R8 (polyR)"),
        ("CCCCCCCCCC", "含禁止的C"),
        ("AAAAAAAA", "缺少必需的R/K"),
        ("RQIKIWFQNRRMKWKK", "Penetratin"),
    ]
    
    print(f"\n使用约束: {cpp_constraints}\n")
    
    for seq, desc in test_cases:
        is_valid, violations = validator.validate(seq)
        
        status = "✓" if is_valid else "✗"
        print(f"{status} {desc}")
        print(f"  序列: {seq}")
        
        if violations:
            print(f"  违规:")
            for v in violations:
                print(f"    - {v}")
        print()
