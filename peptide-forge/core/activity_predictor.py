"""
多肽活性预测引擎
基于文献规则预测CPP/AMP/ACP活性
"""
from dataclasses import dataclass
from typing import List, Dict
import re


@dataclass
class ActivityScore:
    """活性评分"""
    score: float  # 0-1之间
    confidence: float  # 置信度0-1
    category: str  # High/Medium/Low
    evidence: List[str]  # 支持证据列表
    
    def __str__(self) -> str:
        return f"{self.category} ({self.score:.2f}, 置信度{self.confidence:.0%})"


class ActivityPredictor:
    """活性预测器"""
    
    def __init__(self):
        # 氨基酸性质
        self.charged_positive = set('RK')
        self.charged_negative = set('DE')
        self.hydrophobic = set('AILMFWYV')
        self.polar = set('STNQ')
        self.aromatic = set('FWY')
    
    def predict_cpp(self, sequence: str) -> ActivityScore:
        """
        预测CPP (细胞穿透肽) 活性
        
        基于文献规则:
        1. Futaki et al., 2001: Arg-rich sequences, 净电荷+4到+10
        2. Kauffman et al., 2015: R/K比例, 疏水性平衡
        3. Milletti, 2012: 长度8-30, 两亲性
        
        Args:
            sequence: 氨基酸序列
        
        Returns:
            ActivityScore对象
        """
        evidence = []
        score_components = []
        
        seq_len = len(sequence)
        
        # 1. 长度评分 (最佳8-30)
        if 8 <= seq_len <= 30:
            length_score = 1.0
            evidence.append(f"✓ 长度适中 ({seq_len} aa)")
        elif 5 <= seq_len < 8 or 30 < seq_len <= 40:
            length_score = 0.7
            evidence.append(f"⚠ 长度偏离最佳范围 ({seq_len} aa)")
        else:
            length_score = 0.3
            evidence.append(f"✗ 长度不理想 ({seq_len} aa)")
        score_components.append(length_score)
        
        # 2. 正电荷评分
        r_count = sequence.count('R')
        k_count = sequence.count('K')
        positive_count = r_count + k_count
        positive_ratio = positive_count / seq_len
        
        if positive_ratio >= 0.3:
            charge_score = 1.0
            evidence.append(f"✓ 高阳离子含量 ({positive_ratio:.0%}, R={r_count}, K={k_count})")
        elif positive_ratio >= 0.2:
            charge_score = 0.7
            evidence.append(f"⚠ 中等阳离子含量 ({positive_ratio:.0%})")
        else:
            charge_score = 0.3
            evidence.append(f"✗ 阳离子含量低 ({positive_ratio:.0%})")
        score_components.append(charge_score)
        
        # 3. R/K比例 (Arg通常更有效)
        if r_count > 0 and k_count > 0:
            rk_ratio = r_count / (r_count + k_count)
            if rk_ratio >= 0.5:
                rk_score = 1.0
                evidence.append(f"✓ Arg主导 (R/K比例={rk_ratio:.2f})")
            else:
                rk_score = 0.8
                evidence.append(f"⚠ Lys主导 (R/K比例={rk_ratio:.2f})")
        elif r_count > 0:
            rk_score = 1.0
            evidence.append("✓ 只含Arg")
        elif k_count > 0:
            rk_score = 0.6
            evidence.append("⚠ 只含Lys")
        else:
            rk_score = 0.0
            evidence.append("✗ 缺少R和K")
        score_components.append(rk_score)
        
        # 4. 疏水性评分 (需要一定疏水残基)
        hydrophobic_count = sum(1 for aa in sequence if aa in self.hydrophobic)
        hydrophobic_ratio = hydrophobic_count / seq_len
        
        if 0.2 <= hydrophobic_ratio <= 0.5:
            hydro_score = 1.0
            evidence.append(f"✓ 疏水性平衡 ({hydrophobic_ratio:.0%})")
        elif 0.1 <= hydrophobic_ratio < 0.2 or 0.5 < hydrophobic_ratio <= 0.6:
            hydro_score = 0.7
            evidence.append(f"⚠ 疏水性偏离 ({hydrophobic_ratio:.0%})")
        else:
            hydro_score = 0.4
            evidence.append(f"✗ 疏水性不理想 ({hydrophobic_ratio:.0%})")
        score_components.append(hydro_score)
        
        # 5. 序列模式评分
        pattern_score = 0.5  # 默认
        
        # 检查polyR模式 (RRRR...)
        if 'RRRR' in sequence or 'KKKK' in sequence:
            pattern_score = 1.0
            evidence.append("✓ 检测到polyR/K模式 (高效CPP)")
        # 检查交替模式
        elif re.search(r'([RK][^RK]{1,3}){3,}', sequence):
            pattern_score = 0.9
            evidence.append("✓ 检测到R/K分散模式")
        else:
            pattern_score = 0.6
            evidence.append("⚠ 无明显CPP模式")
        score_components.append(pattern_score)
        
        # 计算总分
        final_score = sum(score_components) / len(score_components)
        
        # 分类
        if final_score >= 0.7:
            category = 'High'
            confidence = 0.85
        elif final_score >= 0.5:
            category = 'Medium'
            confidence = 0.70
        else:
            category = 'Low'
            confidence = 0.55
        
        # 添加文献引用
        evidence.append("文献: Futaki2001, Kauffman2015, Milletti2012")
        
        return ActivityScore(
            score=final_score,
            confidence=confidence,
            category=category,
            evidence=evidence
        )
    
    def predict_amp(self, sequence: str) -> ActivityScore:
        """
        预测AMP (抗菌肽) 活性
        
        基于文献规则:
        1. Wang et al., 2016: 两亲性螺旋结构
        2. Brogden, 2005: 阳离子+疏水残基
        3. Yeaman & Yount, 2003: 长度通常12-50
        
        Args:
            sequence: 氨基酸序列
        
        Returns:
            ActivityScore对象
        """
        evidence = []
        score_components = []
        
        seq_len = len(sequence)
        
        # 1. 长度评分
        if 12 <= seq_len <= 50:
            length_score = 1.0
            evidence.append(f"✓ 长度适合AMP ({seq_len} aa)")
        elif 8 <= seq_len < 12 or 50 < seq_len <= 60:
            length_score = 0.6
            evidence.append(f"⚠ 长度偏短/长 ({seq_len} aa)")
        else:
            length_score = 0.3
            evidence.append(f"✗ 长度不适合 ({seq_len} aa)")
        score_components.append(length_score)
        
        # 2. 阳离子含量
        positive_count = sum(1 for aa in sequence if aa in self.charged_positive)
        positive_ratio = positive_count / seq_len
        
        if 0.2 <= positive_ratio <= 0.5:
            charge_score = 1.0
            evidence.append(f"✓ 阳离子含量理想 ({positive_ratio:.0%})")
        elif 0.15 <= positive_ratio < 0.2 or 0.5 < positive_ratio <= 0.6:
            charge_score = 0.7
            evidence.append(f"⚠ 阳离子含量偏离 ({positive_ratio:.0%})")
        else:
            charge_score = 0.4
            evidence.append(f"✗ 阳离子含量不适合 ({positive_ratio:.0%})")
        score_components.append(charge_score)
        
        # 3. 疏水性含量
        hydrophobic_count = sum(1 for aa in sequence if aa in self.hydrophobic)
        hydrophobic_ratio = hydrophobic_count / seq_len
        
        if 0.3 <= hydrophobic_ratio <= 0.6:
            hydro_score = 1.0
            evidence.append(f"✓ 疏水残基含量理想 ({hydrophobic_ratio:.0%})")
        elif 0.2 <= hydrophobic_ratio < 0.3 or 0.6 < hydrophobic_ratio <= 0.7:
            hydro_score = 0.6
            evidence.append(f"⚠ 疏水残基含量偏离 ({hydrophobic_ratio:.0%})")
        else:
            hydro_score = 0.3
            evidence.append(f"✗ 疏水残基含量不适合 ({hydrophobic_ratio:.0%})")
        score_components.append(hydro_score)
        
        # 4. 两亲性评分 (简化版)
        # 检查是否有交替的疏水/亲水区域
        amphipathic_score = 0.5
        
        # 简单检查: 看疏水和亲水残基是否分布均匀
        first_half = sequence[:seq_len//2]
        second_half = sequence[seq_len//2:]
        
        first_hydro = sum(1 for aa in first_half if aa in self.hydrophobic) / len(first_half)
        second_hydro = sum(1 for aa in second_half if aa in self.hydrophobic) / len(second_half)
        
        if abs(first_hydro - second_hydro) < 0.2:
            amphipathic_score = 0.8
            evidence.append("✓ 疏水残基分布均匀 (可能形成两亲性结构)")
        else:
            amphipathic_score = 0.6
            evidence.append("⚠ 疏水残基分布不均")
        score_components.append(amphipathic_score)
        
        # 5. 螺旋倾向
        helix_formers = set('ALEK')  # 螺旋形成氨基酸
        helix_count = sum(1 for aa in sequence if aa in helix_formers)
        helix_ratio = helix_count / seq_len
        
        if helix_ratio >= 0.3:
            helix_score = 1.0
            evidence.append(f"✓ 高螺旋倾向 ({helix_ratio:.0%})")
        elif helix_ratio >= 0.2:
            helix_score = 0.7
            evidence.append(f"⚠ 中等螺旋倾向 ({helix_ratio:.0%})")
        else:
            helix_score = 0.4
            evidence.append(f"✗ 低螺旋倾向 ({helix_ratio:.0%})")
        score_components.append(helix_score)
        
        # 计算总分
        final_score = sum(score_components) / len(score_components)
        
        # 分类
        if final_score >= 0.7:
            category = 'High'
            confidence = 0.75
        elif final_score >= 0.5:
            category = 'Medium'
            confidence = 0.65
        else:
            category = 'Low'
            confidence = 0.50
        
        evidence.append("文献: Wang2016, Brogden2005, Yeaman2003")
        
        return ActivityScore(
            score=final_score,
            confidence=confidence,
            category=category,
            evidence=evidence
        )
    
    def predict_acp(self, sequence: str) -> ActivityScore:
        """
        预测ACP (抗癌肽) 活性
        
        基于文献规则:
        1. Gaspar et al., 2013: 阳离子主导, 针对负电荷癌细胞膜
        2. Hoskin & Ramamoorthy, 2008: 两亲性α-螺旋
        
        Args:
            sequence: 氨基酸序列
        
        Returns:
            ActivityScore对象
        """
        evidence = []
        score_components = []
        
        seq_len = len(sequence)
        
        # 1. 长度评分
        if 10 <= seq_len <= 40:
            length_score = 1.0
            evidence.append(f"✓ 长度适合ACP ({seq_len} aa)")
        else:
            length_score = 0.5
            evidence.append(f"⚠ 长度偏离 ({seq_len} aa)")
        score_components.append(length_score)
        
        # 2. 阳离子含量 (ACP通常需要更高)
        positive_count = sum(1 for aa in sequence if aa in self.charged_positive)
        positive_ratio = positive_count / seq_len
        
        if positive_ratio >= 0.4:
            charge_score = 1.0
            evidence.append(f"✓ 高阳离子含量 ({positive_ratio:.0%}, 适合靶向负电荷癌细胞)")
        elif positive_ratio >= 0.25:
            charge_score = 0.7
            evidence.append(f"⚠ 中等阳离子含量 ({positive_ratio:.0%})")
        else:
            charge_score = 0.3
            evidence.append(f"✗ 阳离子含量低 ({positive_ratio:.0%})")
        score_components.append(charge_score)
        
        # 3. 疏水性
        hydrophobic_count = sum(1 for aa in sequence if aa in self.hydrophobic)
        hydrophobic_ratio = hydrophobic_count / seq_len
        
        if 0.3 <= hydrophobic_ratio <= 0.5:
            hydro_score = 1.0
            evidence.append(f"✓ 疏水性适中 ({hydrophobic_ratio:.0%})")
        else:
            hydro_score = 0.6
            evidence.append(f"⚠ 疏水性偏离 ({hydrophobic_ratio:.0%})")
        score_components.append(hydro_score)
        
        # 4. L/A含量 (常见于ACP)
        la_count = sequence.count('L') + sequence.count('A')
        la_ratio = la_count / seq_len
        
        if la_ratio >= 0.2:
            la_score = 1.0
            evidence.append(f"✓ 高L/A含量 ({la_ratio:.0%})")
        else:
            la_score = 0.6
            evidence.append(f"⚠ L/A含量偏低 ({la_ratio:.0%})")
        score_components.append(la_score)
        
        # 计算总分
        final_score = sum(score_components) / len(score_components)
        
        # 分类
        if final_score >= 0.7:
            category = 'High'
            confidence = 0.70
        elif final_score >= 0.5:
            category = 'Medium'
            confidence = 0.60
        else:
            category = 'Low'
            confidence = 0.45
        
        evidence.append("文献: Gaspar2013, Hoskin2008")
        
        return ActivityScore(
            score=final_score,
            confidence=confidence,
            category=category,
            evidence=evidence
        )
    
    def predict_all(self, sequence: str) -> Dict[str, ActivityScore]:
        """
        预测所有活性
        
        Args:
            sequence: 氨基酸序列
        
        Returns:
            {活性类型: ActivityScore}
        """
        return {
            'CPP': self.predict_cpp(sequence),
            'AMP': self.predict_amp(sequence),
            'ACP': self.predict_acp(sequence)
        }


# 使用示例
if __name__ == '__main__':
    print("活性预测测试\n" + "="*60)
    
    predictor = ActivityPredictor()
    
    # 测试序列
    test_cases = [
        ("YGRKKRRQRRR", "TAT (经典CPP)"),
        ("GIGKFLHSAKKFGKAFVGEIMNS", "Magainin 2 (AMP)"),
        ("KLAKLAKKLAKLAK", "KLA (ACP)"),
    ]
    
    for seq, desc in test_cases:
        print(f"\n{desc}")
        print(f"序列: {seq}")
        print(f"长度: {len(seq)}")
        print()
        
        results = predictor.predict_all(seq)
        
        for activity_type, score in results.items():
            print(f"{activity_type}: {score}")
            for evidence in score.evidence:
                print(f"  {evidence}")
            print()
