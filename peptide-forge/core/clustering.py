"""
序列聚类分析模块
使用编辑距离和层次聚类分析多肽序列
"""
from typing import List, Dict, Tuple
import numpy as np
from sklearn.cluster import AgglomerativeClustering
from collections import Counter
import Levenshtein


class SequenceClusterer:
    """序列聚类器"""
    
    def __init__(self):
        pass
    
    def cluster_sequences(
        self, 
        sequences: List[str], 
        n_clusters: int = 5,
        linkage: str = 'average'
    ) -> Dict:
        """
        对序列进行层次聚类
        
        Args:
            sequences: 序列列表
            n_clusters: 簇数量
            linkage: 聚类方法 ('average', 'complete', 'single')
        
        Returns:
            {
                'labels': 簇标签列表,
                'cluster_sizes': {簇ID: 大小},
                'representatives': {簇ID: 代表序列},
                'within_cluster_similarity': {簇ID: 簇内相似度}
            }
        """
        if len(sequences) < n_clusters:
            raise ValueError(f"序列数({len(sequences)})少于簇数({n_clusters})")
        
        print(f"聚类 {len(sequences)} 条序列到 {n_clusters} 个簇...")
        
        # 1. 计算距离矩阵
        distance_matrix = self._compute_distance_matrix(sequences)
        
        # 2. 层次聚类
        clustering = AgglomerativeClustering(
            n_clusters=n_clusters,
            metric='precomputed',
            linkage=linkage
        )
        
        labels = clustering.fit_predict(distance_matrix)
        
        # 3. 统计簇大小
        cluster_sizes = Counter(labels)
        
        # 4. 选择代表序列
        representatives = self._select_representatives(
            sequences, 
            labels, 
            distance_matrix
        )
        
        # 5. 计算簇内相似度
        within_similarity = self._compute_within_cluster_similarity(
            sequences,
            labels,
            distance_matrix
        )
        
        return {
            'labels': labels.tolist(),
            'cluster_sizes': dict(cluster_sizes),
            'representatives': representatives,
            'within_cluster_similarity': within_similarity
        }
    
    def _compute_distance_matrix(self, sequences: List[str]) -> np.ndarray:
        """
        计算编辑距离矩阵
        
        Args:
            sequences: 序列列表
        
        Returns:
            距离矩阵 (n x n)
        """
        n = len(sequences)
        distance_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i+1, n):
                # 使用Levenshtein距离
                dist = Levenshtein.distance(sequences[i], sequences[j])
                
                # 标准化 (除以较长序列的长度)
                max_len = max(len(sequences[i]), len(sequences[j]))
                normalized_dist = dist / max_len
                
                distance_matrix[i, j] = normalized_dist
                distance_matrix[j, i] = normalized_dist
        
        return distance_matrix
    
    def _select_representatives(
        self,
        sequences: List[str],
        labels: np.ndarray,
        distance_matrix: np.ndarray
    ) -> Dict[int, str]:
        """
        为每个簇选择代表序列 (簇中心)
        
        Args:
            sequences: 序列列表
            labels: 簇标签
            distance_matrix: 距离矩阵
        
        Returns:
            {簇ID: 代表序列}
        """
        representatives = {}
        
        for cluster_id in set(labels):
            # 找到该簇的所有序列索引
            cluster_indices = np.where(labels == cluster_id)[0]
            
            # 计算每个序列到簇内其他序列的平均距离
            avg_distances = []
            for idx in cluster_indices:
                # 到簇内其他序列的距离
                distances_to_others = [
                    distance_matrix[idx, other_idx]
                    for other_idx in cluster_indices
                    if other_idx != idx
                ]
                
                if distances_to_others:
                    avg_dist = np.mean(distances_to_others)
                else:
                    avg_dist = 0.0
                
                avg_distances.append(avg_dist)
            
            # 选择平均距离最小的序列作为代表
            rep_idx = cluster_indices[np.argmin(avg_distances)]
            representatives[cluster_id] = sequences[rep_idx]
        
        return representatives
    
    def _compute_within_cluster_similarity(
        self,
        sequences: List[str],
        labels: np.ndarray,
        distance_matrix: np.ndarray
    ) -> Dict[int, float]:
        """
        计算簇内相似度
        
        Args:
            sequences: 序列列表
            labels: 簇标签
            distance_matrix: 距离矩阵
        
        Returns:
            {簇ID: 平均相似度 (0-1)}
        """
        within_similarity = {}
        
        for cluster_id in set(labels):
            cluster_indices = np.where(labels == cluster_id)[0]
            
            if len(cluster_indices) <= 1:
                within_similarity[cluster_id] = 1.0
                continue
            
            # 计算簇内所有序列对的平均距离
            distances = []
            for i, idx1 in enumerate(cluster_indices):
                for idx2 in cluster_indices[i+1:]:
                    distances.append(distance_matrix[idx1, idx2])
            
            # 转换为相似度 (1 - 距离)
            avg_distance = np.mean(distances)
            similarity = 1.0 - avg_distance
            
            within_similarity[cluster_id] = similarity
        
        return within_similarity
    
    def analyze_conservation(self, sequences: List[str]) -> Dict:
        """
        分析序列保守性
        
        Args:
            sequences: 序列列表
        
        Returns:
            {
                'consensus': 共识序列,
                'conservation_scores': 每个位置的保守性分数,
                'conserved_positions': 高度保守位置 (>90%),
                'variable_positions': 可变位置 (<50%)
            }
        """
        if not sequences:
            return {}
        
        # 对齐长度 (使用最长序列)
        max_len = max(len(seq) for seq in sequences)
        
        # 填充短序列 (用'-'表示gap)
        aligned = [seq.ljust(max_len, '-') for seq in sequences]
        
        # 计算每个位置的氨基酸频率
        position_freqs = []
        consensus = []
        conservation_scores = []
        
        for pos in range(max_len):
            # 该位置所有氨基酸
            amino_acids = [seq[pos] for seq in aligned if seq[pos] != '-']
            
            if not amino_acids:
                consensus.append('-')
                conservation_scores.append(0.0)
                continue
            
            # 频率统计
            freq = Counter(amino_acids)
            total = len(amino_acids)
            
            # 最常见的氨基酸作为共识
            most_common_aa, most_common_count = freq.most_common(1)[0]
            consensus.append(most_common_aa)
            
            # 保守性分数 (最常见氨基酸的频率)
            conservation_score = most_common_count / total
            conservation_scores.append(conservation_score)
            
            position_freqs.append(freq)
        
        # 识别保守和可变位置
        conserved_positions = [
            i for i, score in enumerate(conservation_scores) 
            if score >= 0.9
        ]
        
        variable_positions = [
            i for i, score in enumerate(conservation_scores)
            if score < 0.5
        ]
        
        return {
            'consensus': ''.join(consensus),
            'conservation_scores': conservation_scores,
            'conserved_positions': conserved_positions,
            'variable_positions': variable_positions,
            'position_frequencies': position_freqs
        }
    
    def generate_logo_data(self, sequences: List[str]) -> Dict:
        """
        生成序列Logo数据
        
        Args:
            sequences: 序列列表
        
        Returns:
            Logo数据 (可用于logomaker)
        """
        conservation = self.analyze_conservation(sequences)
        
        # 转换为logomaker需要的格式
        max_len = max(len(seq) for seq in sequences)
        
        # 频率矩阵
        freq_matrix = {}
        
        amino_acids = 'ACDEFGHIKLMNPQRSTVWY'
        for aa in amino_acids:
            freq_matrix[aa] = []
        
        for pos_freq in conservation['position_frequencies']:
            total = sum(pos_freq.values())
            
            for aa in amino_acids:
                freq = pos_freq.get(aa, 0) / total if total > 0 else 0
                freq_matrix[aa].append(freq)
        
        return {
            'frequency_matrix': freq_matrix,
            'consensus': conservation['consensus'],
            'conservation_scores': conservation['conservation_scores']
        }


# 使用示例
if __name__ == '__main__':
    print("序列聚类测试\n" + "="*60)
    
    clusterer = SequenceClusterer()
    
    # 测试序列
    test_sequences = [
        "YGRKKRRQRRR",      # TAT
        "RRRRRRRR",         # R8
        "RRRRRRRRR",        # R9
        "RQIKIWFQNRRMKWKK", # Penetratin
        "KETWWETWWTEWSQPKKKRKV",  # Transportan
        "KLAKLAKKLAKLAK",   # KLA
        "KLALKLALKALKAALKLA", # K-LAK
    ]
    
    print(f"聚类 {len(test_sequences)} 条序列...")
    print()
    
    # 聚类
    result = clusterer.cluster_sequences(test_sequences, n_clusters=3)
    
    print(f"\n聚类结果:")
    print(f"簇数量: {len(result['cluster_sizes'])}")
    
    for cluster_id in sorted(result['cluster_sizes'].keys()):
        size = result['cluster_sizes'][cluster_id]
        rep = result['representatives'][cluster_id]
        sim = result['within_cluster_similarity'][cluster_id]
        
        print(f"\n簇 {cluster_id}:")
        print(f"  大小: {size}")
        print(f"  代表序列: {rep}")
        print(f"  簇内相似度: {sim:.1%}")
        
        # 显示该簇的序列
        cluster_seqs = [
            test_sequences[i] 
            for i, label in enumerate(result['labels']) 
            if label == cluster_id
        ]
        print(f"  成员:")
        for seq in cluster_seqs:
            print(f"    {seq}")
    
    # 保守性分析
    print(f"\n\n保守性分析:")
    conservation = clusterer.analyze_conservation(test_sequences)
    
    print(f"共识序列: {conservation['consensus']}")
    print(f"高度保守位置 (前10个): {conservation['conserved_positions'][:10]}")
    print(f"可变位置 (前10个): {conservation['variable_positions'][:10]}")
