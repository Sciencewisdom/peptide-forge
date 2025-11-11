"""
3D结构预测模块
使用ESMFold API预测多肽3D结构
"""
import requests
import hashlib
import json
from pathlib import Path
from typing import Dict, Optional
import time


class Structure3DError(Exception):
    """3D结构预测错误"""
    pass


class Structure3DPredictor:
    """3D结构预测器"""
    
    def __init__(self, cache_dir: Optional[Path] = None):
        """
        初始化预测器
        
        Args:
            cache_dir: 缓存目录 (默认为项目data/structure_cache)
        """
        if cache_dir is None:
            cache_dir = Path(__file__).parent.parent / 'data' / 'structure_cache'
        
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.api_url = "https://api.esmatlas.com/foldSequence/v1/pdb/"
        self.timeout = 60  # 60秒超时
    
    def predict(self, sequence: str, use_cache: bool = True) -> Dict:
        """
        预测3D结构
        
        Args:
            sequence: 氨基酸序列
            use_cache: 是否使用缓存
        
        Returns:
            {
                'pdb_string': PDB格式字符串,
                'confidence': 平均置信度,
                'source': 'cache' 或 'api'
            }
        
        Raises:
            Structure3DError: 预测失败
        """
        # 检查缓存
        if use_cache:
            cached = self._load_from_cache(sequence)
            if cached:
                print(f"从缓存加载结构 (置信度: {cached['confidence']:.1%})")
                return cached
        
        # 调用API
        print(f"调用ESMFold API预测结构 (序列长度: {len(sequence)})...")
        
        try:
            response = requests.post(
                self.api_url,
                data=sequence,
                headers={'Content-Type': 'text/plain'},
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                pdb_string = response.text
                
                # 提取置信度
                confidence = self._extract_confidence(pdb_string)
                
                result = {
                    'pdb_string': pdb_string,
                    'confidence': confidence,
                    'source': 'api'
                }
                
                # 保存到缓存
                if use_cache:
                    self._save_to_cache(sequence, result)
                
                print(f"✓ 预测成功 (置信度: {confidence:.1%})")
                return result
                
            elif response.status_code == 429:
                raise Structure3DError("API限额已达,请稍后再试")
            elif response.status_code == 400:
                raise Structure3DError(f"序列格式错误: {response.text}")
            else:
                raise Structure3DError(
                    f"API调用失败 (状态码: {response.status_code})"
                )
                
        except requests.Timeout:
            raise Structure3DError(f"API调用超时 (>{self.timeout}秒)")
        except requests.RequestException as e:
            raise Structure3DError(f"网络错误: {e}")
    
    def _get_cache_key(self, sequence: str) -> str:
        """生成缓存键 (序列的MD5哈希)"""
        return hashlib.md5(sequence.encode()).hexdigest()
    
    def _get_cache_path(self, sequence: str) -> Path:
        """获取缓存文件路径"""
        cache_key = self._get_cache_key(sequence)
        return self.cache_dir / f"{cache_key}.json"
    
    def _load_from_cache(self, sequence: str) -> Optional[Dict]:
        """从缓存加载"""
        cache_path = self._get_cache_path(sequence)
        
        if cache_path.exists():
            try:
                with open(cache_path, 'r') as f:
                    data = json.load(f)
                    data['source'] = 'cache'
                    return data
            except:
                pass
        
        return None
    
    def _save_to_cache(self, sequence: str, result: Dict):
        """保存到缓存"""
        cache_path = self._get_cache_path(sequence)
        
        try:
            cache_data = {
                'sequence': sequence,
                'pdb_string': result['pdb_string'],
                'confidence': result['confidence'],
                'timestamp': time.time()
            }
            
            with open(cache_path, 'w') as f:
                json.dump(cache_data, f)
                
        except Exception as e:
            print(f"警告: 缓存保存失败: {e}")
    
    def _extract_confidence(self, pdb_string: str) -> float:
        """
        从PDB字符串提取平均置信度
        ESMFold将置信度存储在B-factor列
        """
        confidences = []
        
        for line in pdb_string.split('\n'):
            if line.startswith('ATOM'):
                try:
                    # PDB格式: B-factor在61-66列
                    b_factor = float(line[60:66].strip())
                    # ESMFold的B-factor范围0-100
                    confidences.append(b_factor / 100.0)
                except:
                    continue
        
        if confidences:
            return sum(confidences) / len(confidences)
        else:
            return 0.5  # 默认值


def visualize_structure_streamlit(pdb_string: str, height: int = 400):
    """
    在Streamlit中可视化3D结构
    
    Args:
        pdb_string: PDB格式字符串
        height: 可视化高度(像素)
    """
    try:
        import streamlit as st
        import py3Dmol
        from stmol import showmol
        
        # 创建3D视图
        view = py3Dmol.view(width=800, height=height)
        view.addModel(pdb_string, 'pdb')
        
        # 设置样式
        view.setStyle({'cartoon': {'color': 'spectrum'}})
        view.setBackgroundColor('white')
        view.zoomTo()
        
        # 显示
        showmol(view, height=height, width=800)
        
    except ImportError:
        import streamlit as st
        st.error("需要安装 stmol 和 py3Dmol: pip install stmol py3Dmol")


def save_pdb_file(pdb_string: str, output_path: Path):
    """
    保存PDB文件
    
    Args:
        pdb_string: PDB格式字符串
        output_path: 输出路径
    """
    with open(output_path, 'w') as f:
        f.write(pdb_string)
    
    print(f"结构已保存到: {output_path}")


# 使用示例
if __name__ == '__main__':
    print("3D结构预测测试\n" + "="*60)
    
    predictor = Structure3DPredictor()
    
    # 测试序列 (TAT peptide)
    test_seq = "YGRKKRRQRRR"
    
    print(f"测试序列: {test_seq}")
    print(f"长度: {len(test_seq)}")
    print()
    
    try:
        # 预测结构
        result = predictor.predict(test_seq)
        
        print(f"\n预测结果:")
        print(f"  来源: {result['source']}")
        print(f"  置信度: {result['confidence']:.2%}")
        print(f"  PDB长度: {len(result['pdb_string'])} 字符")
        
        # 保存PDB文件
        output_dir = Path(__file__).parent.parent / 'data'
        output_path = output_dir / f"{test_seq[:10]}_structure.pdb"
        save_pdb_file(result['pdb_string'], output_path)
        
        # 测试缓存
        print("\n测试缓存...")
        result2 = predictor.predict(test_seq)
        print(f"第二次预测来源: {result2['source']}")
        
    except Structure3DError as e:
        print(f"\n预测失败: {e}")
        print("这可能是网络问题或API限额")
