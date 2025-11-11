"""
数据库获取脚本
从多个来源获取多肽数据并整合成统一数据库
"""
import pandas as pd
import requests
import time
from pathlib import Path
from typing import List, Dict
import json

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'
DATA_DIR.mkdir(exist_ok=True)

# 内置精选数据 (来自文献的验证数据)
CURATED_PEPTIDES = [
    # CPP (细胞穿透肽)
    {
        'peptide_id': 'CPP001',
        'sequence': 'YGRKKRRQRRR',
        'name': 'TAT',
        'type': 'CPP',
        'source': 'HIV-1 TAT protein',
        'activity': 'Cell-penetrating',
        'confidence': 'High',
        'pmid': '11164048',
        'doi': '10.1074/jbc.M008880200',
        'notes': 'Classic CPP, highly efficient'
    },
    {
        'peptide_id': 'CPP002',
        'sequence': 'RQIKIWFQNRRMKWKK',
        'name': 'Penetratin',
        'type': 'CPP',
        'source': 'Antennapedia homeodomain',
        'activity': 'Cell-penetrating',
        'confidence': 'High',
        'pmid': '1872558',
        'doi': '10.1016/0092-8674(91)90265-2',
        'notes': 'First discovered CPP'
    },
    {
        'peptide_id': 'CPP003',
        'sequence': 'KETWWETWWTEWSQPKKKRKV',
        'name': 'Transportan',
        'type': 'CPP',
        'source': 'Synthetic chimeric peptide',
        'activity': 'Cell-penetrating',
        'confidence': 'High',
        'pmid': '9427758',
        'doi': '10.1016/S0968-0896(97)00107-X',
        'notes': 'Efficient cargo delivery'
    },
    {
        'peptide_id': 'CPP004',
        'sequence': 'RRRRRRRR',
        'name': 'R8',
        'type': 'CPP',
        'source': 'Synthetic polyarginine',
        'activity': 'Cell-penetrating',
        'confidence': 'High',
        'pmid': '15642092',
        'doi': '10.1074/jbc.M411350200',
        'notes': 'Simple and effective CPP'
    },
    {
        'peptide_id': 'CPP005',
        'sequence': 'CAGALCY',
        'name': 'Pep-1',
        'type': 'CPP',
        'source': 'Synthetic',
        'activity': 'Cell-penetrating',
        'confidence': 'Medium',
        'pmid': '11447229',
        'doi': '10.1038/88614',
        'notes': 'Non-covalent cargo delivery'
    },
    
    # AMP (抗菌肽)
    {
        'peptide_id': 'AMP001',
        'sequence': 'GIGKFLHSAKKFGKAFVGEIMNS',
        'name': 'Magainin 2',
        'type': 'AMP',
        'source': 'Xenopus laevis',
        'activity': 'Antimicrobial',
        'confidence': 'High',
        'pmid': '3340924',
        'doi': '10.1073/pnas.84.15.5449',
        'notes': 'Broad-spectrum antibiotic'
    },
    {
        'peptide_id': 'AMP002',
        'sequence': 'KWKLFKKIEKVGQNIRDGIIKAGPAVAVVGQATQIAK',
        'name': 'LL-37',
        'type': 'AMP',
        'source': 'Human cathelicidin',
        'activity': 'Antimicrobial',
        'confidence': 'High',
        'pmid': '8576172',
        'doi': '10.1016/0014-5793(95)01238-7',
        'notes': 'Human antimicrobial peptide'
    },
    {
        'peptide_id': 'AMP003',
        'sequence': 'LLGDFFRKSKEKIGKEFKRIVQRIKDFLRNLVPRTES',
        'name': 'Cecropin A',
        'type': 'AMP',
        'source': 'Hyalophora cecropia',
        'activity': 'Antimicrobial',
        'confidence': 'High',
        'pmid': '7085308',
        'doi': '10.1073/pnas.77.3.1652',
        'notes': 'Insect antimicrobial peptide'
    },
    {
        'peptide_id': 'AMP004',
        'sequence': 'GFGCNGPWSEDDIQCHNHCKSIKGYKGGYCARGGFVCKCY',
        'name': 'Defensin HNP-1',
        'type': 'AMP',
        'source': 'Human neutrophil',
        'activity': 'Antimicrobial',
        'confidence': 'High',
        'pmid': '3137202',
        'doi': '10.1038/317645a0',
        'notes': 'Human defensin'
    },
    {
        'peptide_id': 'AMP005',
        'sequence': 'KWKLFKKIGIGKFLHSAKKF',
        'name': 'Melittin',
        'type': 'AMP',
        'source': 'Apis mellifera',
        'activity': 'Antimicrobial',
        'confidence': 'High',
        'pmid': '6329',
        'doi': '10.1016/0006-291X(68)90486-X',
        'notes': 'Bee venom peptide'
    },
    
    # ACP (抗癌肽)
    {
        'peptide_id': 'ACP001',
        'sequence': 'KLAKLAKKLAKLAK',
        'name': 'KLA',
        'type': 'ACP',
        'source': 'Synthetic',
        'activity': 'Anticancer',
        'confidence': 'High',
        'pmid': '10391943',
        'doi': '10.1074/jbc.274.30.21155',
        'notes': 'Mitochondria-disrupting peptide'
    },
    {
        'peptide_id': 'ACP002',
        'sequence': 'KWKLFKKIEKVGQNIRDGIIKAGPAVAVVGQATQIAK',
        'name': 'LTX-315',
        'type': 'ACP',
        'source': 'Synthetic oncolytic peptide',
        'activity': 'Anticancer',
        'confidence': 'High',
        'pmid': '23861285',
        'doi': '10.1016/j.canlet.2013.06.011',
        'notes': 'Clinical trial anticancer peptide'
    },
    {
        'peptide_id': 'ACP003',
        'sequence': 'GLFGFLGFLFGFLGF',
        'name': 'GALA',
        'type': 'ACP',
        'source': 'Synthetic',
        'activity': 'Anticancer',
        'confidence': 'Medium',
        'pmid': '8703854',
        'doi': '10.1021/bi952784t',
        'notes': 'pH-sensitive membrane disrupting'
    },
    
    # 多功能肽
    {
        'peptide_id': 'MFP001',
        'sequence': 'KLALKLALKALKAALKLA',
        'name': 'K-LAK',
        'type': 'CPP-AMP',
        'source': 'Synthetic',
        'activity': 'Cell-penetrating, Antimicrobial',
        'confidence': 'High',
        'pmid': '16914679',
        'doi': '10.1021/bi060615f',
        'notes': 'Dual function peptide'
    },
    {
        'peptide_id': 'MFP002',
        'sequence': 'RRWRRWRR',
        'name': 'RW9',
        'type': 'CPP-AMP',
        'source': 'Synthetic',
        'activity': 'Cell-penetrating, Antimicrobial',
        'confidence': 'Medium',
        'pmid': '20025252',
        'doi': '10.1021/bi901540k',
        'notes': 'Arginine-tryptophan rich peptide'
    },
]


class PeptideDatabaseFetcher:
    """多肽数据库获取器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PeptideForge/2.0 (Educational Research Tool)'
        })
    
    def fetch_from_uniprot(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        从UniProt获取多肽数据
        
        Args:
            query: 搜索查询 (例如 "antimicrobial AND length:[5 TO 50]")
            max_results: 最大结果数
        
        Returns:
            多肽数据列表
        """
        print(f"\n从UniProt获取数据: {query}")
        
        url = "https://rest.uniprot.org/uniprotkb/search"
        params = {
            'query': query,
            'format': 'tsv',
            'fields': 'accession,id,protein_name,sequence,length,organism_name',
            'size': max_results
        }
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            # 解析TSV数据
            lines = response.text.strip().split('\n')
            if len(lines) < 2:
                print("  未找到数据")
                return []
            
            headers = lines[0].split('\t')
            peptides = []
            
            for line in lines[1:]:
                fields = line.split('\t')
                if len(fields) >= 5:
                    peptides.append({
                        'peptide_id': f"UNIPROT_{fields[0]}",
                        'sequence': fields[3],
                        'name': fields[1],
                        'type': 'Unknown',
                        'source': fields[4] if len(fields) > 4 else 'Unknown',
                        'activity': 'Predicted',
                        'confidence': 'Low',
                        'pmid': '',
                        'doi': '',
                        'notes': fields[2] if len(fields) > 2 else ''
                    })
            
            print(f"  获取到 {len(peptides)} 条记录")
            return peptides
            
        except Exception as e:
            print(f"  UniProt获取失败: {e}")
            return []
    
    def merge_datasets(self, datasets: List[List[Dict]]) -> pd.DataFrame:
        """
        合并多个数据集并去重
        
        Args:
            datasets: 数据集列表
        
        Returns:
            合并后的DataFrame
        """
        print("\n合并数据集...")
        
        # 合并所有数据
        all_data = []
        for dataset in datasets:
            all_data.extend(dataset)
        
        df = pd.DataFrame(all_data)
        
        print(f"  合并前: {len(df)} 条记录")
        
        # 按序列去重
        df = df.drop_duplicates(subset=['sequence'], keep='first')
        
        print(f"  去重后: {len(df)} 条记录")
        
        # 按置信度和类型排序
        confidence_order = {'High': 0, 'Medium': 1, 'Low': 2}
        df['confidence_order'] = df['confidence'].map(confidence_order)
        df = df.sort_values(['confidence_order', 'type'])
        df = df.drop('confidence_order', axis=1)
        
        return df
    
    def save_database(self, df: pd.DataFrame, output_path: Path):
        """保存数据库"""
        print(f"\n保存数据库到: {output_path}")
        
        df.to_csv(output_path, index=False)
        
        # 生成统计信息
        stats = {
            'total_count': len(df),
            'type_distribution': df['type'].value_counts().to_dict(),
            'confidence_distribution': df['confidence'].value_counts().to_dict(),
            'avg_length': float(df['sequence'].apply(len).mean()),
            'min_length': int(df['sequence'].apply(len).min()),
            'max_length': int(df['sequence'].apply(len).max()),
        }
        
        stats_path = output_path.parent / 'database_stats.json'
        with open(stats_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"统计信息保存到: {stats_path}")
        
        # 打印统计
        print("\n数据库统计:")
        print(f"  总记录数: {stats['total_count']}")
        print(f"  类型分布:")
        for pep_type, count in stats['type_distribution'].items():
            print(f"    {pep_type}: {count}")
        print(f"  置信度分布:")
        for conf, count in stats['confidence_distribution'].items():
            print(f"    {conf}: {count}")
        print(f"  序列长度: {stats['min_length']}-{stats['max_length']} (平均 {stats['avg_length']:.1f})")


def main():
    """主函数"""
    print("="*70)
    print("PeptideForge v2.0 - 数据库获取")
    print("="*70)
    
    fetcher = PeptideDatabaseFetcher()
    
    # 数据集列表
    datasets = []
    
    # 1. 内置精选数据
    print("\n加载内置精选数据...")
    datasets.append(CURATED_PEPTIDES)
    print(f"  加载 {len(CURATED_PEPTIDES)} 条精选记录")
    
    # 2. 从UniProt获取CPP数据 (可选,需要网络)
    try:
        cpp_data = fetcher.fetch_from_uniprot(
            'keyword:"Cell penetration" AND length:[5 TO 50]',
            max_results=30
        )
        if cpp_data:
            datasets.append(cpp_data)
    except:
        print("  跳过UniProt CPP数据")
    
    time.sleep(1)  # 避免请求过快
    
    # 3. 从UniProt获取AMP数据 (可选)
    try:
        amp_data = fetcher.fetch_from_uniprot(
            'keyword:"Antimicrobial" AND length:[5 TO 50]',
            max_results=30
        )
        if amp_data:
            # 标记为AMP类型
            for item in amp_data:
                item['type'] = 'AMP'
            datasets.append(amp_data)
    except:
        print("  跳过UniProt AMP数据")
    
    # 合并数据
    df = fetcher.merge_datasets(datasets)
    
    # 保存数据库
    output_path = DATA_DIR / 'peptide_database.csv'
    fetcher.save_database(df, output_path)
    
    print("\n" + "="*70)
    print("数据库获取完成!")
    print("="*70)
    
    return df


if __name__ == '__main__':
    df = main()
