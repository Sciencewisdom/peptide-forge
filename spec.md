GitHub Copilot 驱动的多肽药物设计平台 - 完整 Spec
📋 项目概览
text

项目名称: PeptideForge (多肽智造平台)
核心功能: AI辅助多肽药物序列设计与性质预测
技术栈: Python + Streamlit + ESM-2 + Biopython
开发方式: GitHub Copilot 辅助编码
预计时间: 3-4天
🗂️ 项目目录结构
text

peptide-forge/
├── README.md                    # 项目说明
├── requirements.txt             # 依赖列表
├── config.yaml                  # 配置文件
├── .env.example                # 环境变量模板
│
├── app.py                      # Streamlit 主应用 ⭐ 入口
│
├── core/                       # 核心功能模块
│   ├── __init__.py
│   ├── generator.py           # 序列生成引擎
│   ├── predictor.py           # 性质预测器
│   ├── scorer.py              # 评分系统
│   └── embedder.py            # ESM-2 嵌入提取
│
├── models/                     # 数据模型
│   ├── __init__.py
│   ├── peptide.py             # Peptide 数据类
│   └── config.py              # 配置数据类
│
├── utils/                      # 工具函数
│   ├── __init__.py
│   ├── amino_acids.py         # 氨基酸相关常量
│   ├── visualization.py       # 可视化工具
│   └── validators.py          # 输入验证
│
├── data/                       # 数据文件
│   ├── known_peptides.csv     # 已知活性肽数据库
│   ├── amino_acid_props.json  # 氨基酸性质
│   └── templates/             # 模板序列
│
├── tests/                      # 测试文件
│   ├── test_generator.py
│   ├── test_predictor.py
│   └── test_integration.py
│
└── notebooks/                  # Jupyter 笔记本（验证用）
    └── validation.ipynb
📝 详细文件 Spec（Copilot 友好）
1. requirements.txt
txt

# Core dependencies
streamlit==1.28.0
numpy==1.24.3
pandas==2.0.3
scipy==1.11.2

# Bio-computing
biopython==1.81
peptides==0.3.2

# Machine Learning
torch==2.1.0
transformers==4.35.0
scikit-learn==1.3.0

# Visualization
matplotlib==3.7.2
seaborn==0.12.2
plotly==5.17.0
py3Dmol==2.0.3

# Utilities
pyyaml==6.0.1
python-dotenv==1.0.0
requests==2.31.0
2. config.yaml
YAML

# Model Configuration
model:
  name: "facebook/esm2_t30_150M_UR50D"
  device: "cuda"  # or "cpu"
  precision: "fp16"  # fp16 or fp32
  batch_size: 16

# Generation Parameters
generation:
  default_num_candidates: 100
  max_sequence_length: 50
  min_sequence_length: 5
  mutation_rate: 0.3
  max_mutations_per_sequence: 3

# Property Prediction
properties:
  calculate:
    - molecular_weight
    - charge
    - hydrophobicity
    - isoelectric_point
    - instability_index
    - aliphatic_index
    - aromaticity
  
  thresholds:
    solubility_charge_min: -2
    solubility_charge_max: 2
    stability_index_max: 40
    max_molecular_weight: 3000

# Scoring Weights
scoring:
  weights:
    solubility: 0.3
    stability: 0.3
    synthesizability: 0.2
    novelty: 0.2

# UI Configuration
ui:
  title: "🧬 PeptideForge - AI多肽设计平台"
  page_icon: "🧬"
  layout: "wide"
  theme: "light"
3. models/peptide.py
Python

"""
Peptide data model with properties calculation.
This file defines the core Peptide class that Copilot will help implement.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, List
import numpy as np
from peptides import Peptide as PeptideCalculator


@dataclass
class PeptideSequence:
    """
    Represents a peptide sequence with computed properties.
    
    Attributes:
        sequence: Amino acid sequence in single-letter code (e.g., "ALAPEPTIDE")
        properties: Dictionary of computed physicochemical properties
        score: Overall quality score (0-100)
        embedding: Optional ESM-2 embedding vector
        structure_pdb: Optional 3D structure in PDB format
    """
    sequence: str
    properties: Dict[str, float] = field(default_factory=dict)
    score: float = 0.0
    embedding: Optional[np.ndarray] = None
    structure_pdb: Optional[str] = None
    
    def __post_init__(self):
        """Validate sequence and compute basic properties."""
        # TODO: Copilot will help implement:
        # 1. Validate sequence contains only valid amino acids
        # 2. Compute all properties using peptides library
        # 3. Cache results in self.properties dict
        pass
    
    def compute_properties(self) -> Dict[str, float]:
        """
        Compute all physicochemical properties using peptides library.
        
        Returns:
            Dictionary with keys:
            - molecular_weight: in Daltons
            - charge: at pH 7.4
            - hydrophobicity: Kyte-Doolittle scale
            - isoelectric_point: pI value
            - instability_index: Guruprasad's index
            - aliphatic_index: Ikai's index
            - aromaticity: Fraction of aromatic residues
        """
        # TODO: Copilot implementation
        # Use: pep = PeptideCalculator(self.sequence)
        # Then call: pep.molecular_weight(), pep.charge(), etc.
        pass
    
    def compute_solubility_score(self) -> float:
        """
        Estimate solubility score (0-100) based on charge and hydrophobicity.
        Higher score = more soluble.
        
        Logic:
        - Optimal charge: -1 to +2 at pH 7.4
        - Optimal hydrophobicity: negative (hydrophilic)
        """
        # TODO: Copilot will implement scoring logic
        pass
    
    def compute_stability_score(self) -> float:
        """
        Estimate stability score (0-100) based on instability index.
        Instability index < 40 is considered stable.
        """
        # TODO: Copilot implementation
        pass
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        # TODO: Return dict with sequence, properties, score
        pass
4. core/generator.py
Python

"""
Peptide sequence generator using mutation-based approach.
Generates candidate sequences from template peptides.
"""

from typing import List, Optional, Set
import random
import numpy as np
from models.peptide import PeptideSequence
from utils.amino_acids import AMINO_ACIDS, MUTATION_PREFERENCES


class PeptideGenerator:
    """
    Generates peptide sequences using intelligent mutation strategies.
    
    Methods:
        generate_from_template: Mutate existing peptide
        generate_random: Create random sequences
        generate_focused: Generate sequences targeting specific properties
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize generator with optional random seed.
        
        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def generate_from_template(
        self,
        template: str,
        num_candidates: int = 100,
        mutation_rate: float = 0.3,
        max_mutations: int = 3,
        allowed_positions: Optional[List[int]] = None
    ) -> List[PeptideSequence]:
        """
        Generate candidate peptides by mutating a template sequence.
        
        Args:
            template: Template peptide sequence (e.g., "ALAPEPTIDE")
            num_candidates: Number of variants to generate
            mutation_rate: Probability of mutating each position (0-1)
            max_mutations: Maximum mutations per candidate
            allowed_positions: Specific positions to mutate (None = all)
        
        Returns:
            List of PeptideSequence objects
        
        Algorithm:
            1. For each candidate:
                - Randomly select 1-max_mutations positions
                - Replace with random amino acid
                - Bias towards conservative substitutions
            2. Remove duplicates
            3. Create PeptideSequence objects
        """
        # TODO: Copilot will implement:
        # 1. Loop num_candidates times
        # 2. For each iteration, create mutated sequence
        # 3. Track generated sequences to avoid duplicates
        # 4. Return list of PeptideSequence objects
        
        candidates = []
        seen_sequences = set()
        
        # Copilot will complete the implementation
        
        return candidates
    
    def _select_mutation_positions(
        self,
        sequence_length: int,
        mutation_rate: float,
        max_mutations: int,
        allowed_positions: Optional[List[int]] = None
    ) -> List[int]:
        """
        Select positions to mutate based on mutation rate.
        
        Returns:
            List of position indices to mutate
        """
        # TODO: Copilot implementation
        # Use random sampling with mutation_rate probability
        pass
    
    def _get_conservative_mutation(self, original_aa: str) -> str:
        """
        Get a conservative amino acid substitution.
        
        Args:
            original_aa: Original amino acid (single letter)
        
        Returns:
            Substitute amino acid (biased towards similar properties)
        
        Conservative substitution rules:
        - Hydrophobic -> Hydrophobic (I, L, V, M)
        - Positive -> Positive (K, R, H)
        - Negative -> Negative (D, E)
        - Polar -> Polar (S, T, N, Q)
        - Aromatic -> Aromatic (F, Y, W)
        """
        # TODO: Copilot will implement using MUTATION_PREFERENCES dict
        pass
    
    def generate_random(
        self,
        length: int,
        num_sequences: int = 100,
        amino_acid_distribution: Optional[dict] = None
    ) -> List[PeptideSequence]:
        """
        Generate completely random peptide sequences.
        
        Args:
            length: Sequence length
            num_sequences: Number to generate
            amino_acid_distribution: Custom AA frequency (None = uniform)
        
        Returns:
            List of random PeptideSequence objects
        """
        # TODO: Copilot implementation
        # Use np.random.choice with distribution weights
        pass
    
    def generate_focused(
        self,
        target_property: str,
        target_value: float,
        length: int,
        num_sequences: int = 100
    ) -> List[PeptideSequence]:
        """
        Generate sequences targeting specific property values.
        
        Args:
            target_property: Property to optimize ('charge', 'hydrophobicity', etc.)
            target_value: Desired property value
            length: Sequence length
            num_sequences: Number to generate
        
        Returns:
            List of PeptideSequence objects biased towards target
        
        Example:
            generator.generate_focused('charge', 2.0, 10)
            # Generates sequences with net charge ~+2
        """
        # TODO: Advanced feature - Copilot will implement
        # Strategy: Use amino acid composition biasing
        pass
5. core/predictor.py
Python

"""
Peptide property predictor using peptides library and optional ML models.
"""

from typing import Dict, List, Optional
import numpy as np
from peptides import Peptide
from models.peptide import PeptideSequence


class PropertyPredictor:
    """
    Predicts physicochemical properties of peptides.
    
    Uses:
    - peptides library for basic properties
    - Optional ML models for advanced predictions
    """
    
    def __init__(self, use_ml_models: bool = False):
        """
        Initialize predictor.
        
        Args:
            use_ml_models: Whether to use ML models (requires trained models)
        """
        self.use_ml_models = use_ml_models
        # TODO: Load ML models if use_ml_models=True
    
    def predict_all_properties(self, sequence: str) -> Dict[str, float]:
        """
        Predict all available properties for a sequence.
        
        Args:
            sequence: Peptide sequence (e.g., "ALAPEPTIDE")
        
        Returns:
            Dictionary with property names and values:
            {
                'molecular_weight': 843.9,
                'charge': 0.1,
                'hydrophobicity': -0.34,
                'isoelectric_point': 6.02,
                'instability_index': 38.2,
                'aliphatic_index': 75.3,
                'aromaticity': 0.1,
                'boman_index': 2.3,
                'hydrophobic_moment': 0.25
            }
        """
        # TODO: Copilot will implement using peptides library
        # Example:
        # pep = Peptide(sequence)
        # return {
        #     'molecular_weight': pep.molecular_weight(),
        #     'charge': pep.charge(pH=7.4),
        #     ...
        # }
        pass
    
    def predict_solubility(self, sequence: str) -> Dict[str, float]:
        """
        Predict solubility-related metrics.
        
        Returns:
            {
                'solubility_score': 0-100,
                'charge_at_ph7': float,
                'hydrophobicity': float,
                'prediction': 'High' | 'Medium' | 'Low'
            }
        
        Logic:
        - Solubility score combines charge and hydrophobicity
        - Optimal: charge between -1 and +2, negative hydrophobicity
        """
        # TODO: Copilot implementation
        pass
    
    def predict_stability(self, sequence: str) -> Dict[str, float]:
        """
        Predict peptide stability metrics.
        
        Returns:
            {
                'stability_score': 0-100,
                'instability_index': float,
                'aliphatic_index': float,
                'prediction': 'Stable' | 'Unstable'
            }
        
        Stable if instability_index < 40
        """
        # TODO: Copilot implementation
        pass
    
    def predict_cell_penetration(self, sequence: str) -> Dict[str, float]:
        """
        Predict cell-penetrating peptide (CPP) potential.
        
        Returns:
            {
                'cpp_score': 0-100,
                'charge': float,
                'hydrophobic_residue_ratio': float,
                'prediction': 'High' | 'Low'
            }
        
        CPP characteristics:
        - Positive charge (R, K rich)
        - Length 10-30 AA
        - Moderate hydrophobicity
        """
        # TODO: Copilot implementation
        # Check for high positive charge and hydrophobic residues
        pass
    
    def predict_synthesis_difficulty(self, sequence: str) -> Dict[str, float]:
        """
        Estimate peptide synthesis difficulty.
        
        Returns:
            {
                'difficulty_score': 0-100 (higher = harder),
                'length': int,
                'problematic_residues': List[str],
                'aggregation_risk': 'High' | 'Low'
            }
        
        Difficult factors:
        - Length > 30 AA
        - High hydrophobicity (aggregation)
        - C, M (oxidation-prone)
        """
        # TODO: Copilot implementation
        pass
    
    def batch_predict(self, sequences: List[str]) -> List[Dict[str, float]]:
        """
        Predict properties for multiple sequences efficiently.
        
        Args:
            sequences: List of peptide sequences
        
        Returns:
            List of property dictionaries
        """
        # TODO: Copilot implementation
        # Use list comprehension or parallel processing
        pass
6. core/scorer.py
Python

"""
Peptide scoring system to rank candidates.
"""

from typing import Dict, List
import numpy as np
from models.peptide import PeptideSequence


class PeptideScorer:
    """
    Scores and ranks peptide candidates based on multiple criteria.
    """
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        Initialize scorer with custom weights.
        
        Args:
            weights: Dictionary of scoring weights, e.g.:
            {
                'solubility': 0.3,
                'stability': 0.3,
                'synthesizability': 0.2,
                'novelty': 0.2
            }
        """
        self.weights = weights or {
            'solubility': 0.3,
            'stability': 0.3,
            'synthesizability': 0.2,
            'novelty': 0.2
        }
    
    def score_peptide(
        self,
        peptide: PeptideSequence,
        requirements: Optional[Dict[str, any]] = None
    ) -> float:
        """
        Calculate overall score for a peptide.
        
        Args:
            peptide: PeptideSequence object with computed properties
            requirements: Optional user requirements, e.g.:
            {
                'min_charge': 0,
                'max_length': 20,
                'require_cpp': True
            }
        
        Returns:
            Score from 0-100
        
        Algorithm:
            1. Calculate subscores for each criterion
            2. Apply weighted average
            3. Apply penalties for violating requirements
        """
        # TODO: Copilot implementation
        # 1. Get solubility score from peptide.properties
        # 2. Get stability score
        # 3. Calculate synthesizability score
        # 4. Calculate novelty score
        # 5. Weighted sum
        # 6. Apply requirement penalties
        pass
    
    def _calculate_solubility_subscore(self, properties: Dict) -> float:
        """
        Convert solubility properties to 0-100 score.
        
        Logic:
        - Optimal charge: -1 to +2
        - Optimal hydrophobicity: < 0 (hydrophilic)
        """
        # TODO: Copilot implementation
        pass
    
    def _calculate_stability_subscore(self, properties: Dict) -> float:
        """
        Convert stability properties to 0-100 score.
        
        Logic:
        - Instability index < 40 is good
        - Higher aliphatic index is better
        """
        # TODO: Copilot implementation
        pass
    
    def _calculate_synthesizability_subscore(self, sequence: str) -> float:
        """
        Score based on synthesis difficulty.
        
        Penalties:
        - Length > 25: -10 points
        - High C/M content: -5 points per residue
        - Consecutive hydrophobic: -10 points
        """
        # TODO: Copilot implementation
        pass
    
    def _calculate_novelty_subscore(
        self,
        sequence: str,
        known_sequences: Optional[List[str]] = None
    ) -> float:
        """
        Score based on novelty (dissimilarity to known peptides).
        
        Uses simple Hamming distance or sequence alignment.
        """
        # TODO: Copilot implementation
        # If no known_sequences, return 50 (neutral)
        pass
    
    def rank_peptides(
        self,
        peptides: List[PeptideSequence],
        top_k: int = 10
    ) -> List[PeptideSequence]:
        """
        Rank peptides by score and return top K.
        
        Args:
            peptides: List of PeptideSequence objects
            top_k: Number of top candidates to return
        
        Returns:
            Sorted list of top K peptides
        """
        # TODO: Copilot implementation
        # 1. Score all peptides
        # 2. Sort by score descending
        # 3. Return top_k
        pass
7. core/embedder.py
Python

"""
ESM-2 embedding extraction for advanced analysis.
Optional module - only loaded if GPU available.
"""

from typing import List, Optional
import torch
from transformers import AutoTokenizer, EsmModel
import numpy as np


class ESMEmbedder:
    """
    Extract ESM-2 embeddings for peptide sequences.
    Useful for clustering, similarity search, and advanced ML.
    """
    
    def __init__(
        self,
        model_name: str = "facebook/esm2_t30_150M_UR50D",
        device: str = "cuda"
    ):
        """
        Initialize ESM-2 model.
        
        Args:
            model_name: HuggingFace model identifier
            device: 'cuda' or 'cpu'
        """
        # TODO: Copilot will implement:
        # 1. Check if CUDA available
        # 2. Load tokenizer and model
        # 3. Move model to device
        # 4. Set to eval mode
        
        self.device = device if torch.cuda.is_available() else "cpu"
        print(f"Loading ESM-2 model on {self.device}...")
        
        # Load model (Copilot will complete)
        self.tokenizer = None  # AutoTokenizer.from_pretrained(...)
        self.model = None      # EsmModel.from_pretrained(...)
        
        print("ESM-2 model loaded successfully")
    
    def get_embedding(self, sequence: str) -> np.ndarray:
        """
        Get embedding vector for a single sequence.
        
        Args:
            sequence: Peptide sequence
        
        Returns:
            Embedding vector (shape: [hidden_size])
            Uses CLS token representation
        """
        # TODO: Copilot implementation
        # 1. Tokenize sequence
        # 2. Run through model
        # 3. Extract CLS token embedding
        # 4. Convert to numpy
        pass
    
    def get_embeddings_batch(
        self,
        sequences: List[str],
        batch_size: int = 16
    ) -> np.ndarray:
        """
        Get embeddings for multiple sequences efficiently.
        
        Args:
            sequences: List of peptide sequences
            batch_size: Batch size for processing
        
        Returns:
            Embedding matrix (shape: [num_sequences, hidden_size])
        """
        # TODO: Copilot implementation
        # Process in batches to avoid OOM
        pass
    
    def compute_similarity(
        self,
        seq1: str,
        seq2: str,
        metric: str = "cosine"
    ) -> float:
        """
        Compute similarity between two sequences.
        
        Args:
            seq1: First sequence
            seq2: Second sequence
            metric: 'cosine' or 'euclidean'
        
        Returns:
            Similarity score (0-1 for cosine, distance for euclidean)
        """
        # TODO: Copilot implementation
        # 1. Get embeddings for both
        # 2. Calculate similarity
        pass
8. utils/amino_acids.py
Python

"""
Amino acid constants and properties.
"""

# Standard 20 amino acids
AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"

# Amino acid properties
AA_PROPERTIES = {
    'A': {'name': 'Alanine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'C': {'name': 'Cysteine', 'hydrophobic': True, 'polar': True, 'charge': 0},
    'D': {'name': 'Aspartic acid', 'hydrophobic': False, 'polar': True, 'charge': -1},
    'E': {'name': 'Glutamic acid', 'hydrophobic': False, 'polar': True, 'charge': -1},
    'F': {'name': 'Phenylalanine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'G': {'name': 'Glycine', 'hydrophobic': False, 'polar': False, 'charge': 0},
    'H': {'name': 'Histidine', 'hydrophobic': False, 'polar': True, 'charge': 0.1},
    'I': {'name': 'Isoleucine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'K': {'name': 'Lysine', 'hydrophobic': False, 'polar': True, 'charge': 1},
    'L': {'name': 'Leucine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'M': {'name': 'Methionine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'N': {'name': 'Asparagine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'P': {'name': 'Proline', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'Q': {'name': 'Glutamine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'R': {'name': 'Arginine', 'hydrophobic': False, 'polar': True, 'charge': 1},
    'S': {'name': 'Serine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'T': {'name': 'Threonine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'V': {'name': 'Valine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'W': {'name': 'Tryptophan', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'Y': {'name': 'Tyrosine', 'hydrophobic': True, 'polar': True, 'charge': 0},
}

# Conservative mutation preferences
MUTATION_PREFERENCES = {
    # Hydrophobic
    'I': ['L', 'V', 'M', 'A'],
    'L': ['I', 'V', 'M', 'A'],
    'V': ['I', 'L', 'A'],
    'M': ['L', 'I', 'V'],
    'A': ['V', 'G', 'S'],
    
    # Aromatic
    'F': ['Y', 'W', 'L'],
    'Y': ['F', 'W'],
    'W': ['Y', 'F'],
    
    # Positive
    'K': ['R', 'H'],
    'R': ['K', 'H'],
    'H': ['K', 'R'],
    
    # Negative
    'D': ['E', 'N'],
    'E': ['D', 'Q'],
    
    # Polar
    'S': ['T', 'A', 'C'],
    'T': ['S', 'A'],
    'N': ['D', 'Q', 'S'],
    'Q': ['E', 'N'],
    
    # Special
    'C': ['S', 'A'],
    'G': ['A', 'S'],
    'P': ['A', 'G'],
}

# Hydrophobicity scales (Kyte-Doolittle)
HYDROPHOBICITY = {
    'I': 4.5, 'V': 4.2, 'L': 3.8, 'F': 2.8, 'C': 2.5,
    'M': 1.9, 'A': 1.8, 'G': -0.4, 'T': -0.7, 'S': -0.8,
    'W': -0.9, 'Y': -1.3, 'P': -1.6, 'H': -3.2, 'E': -3.5,
    'Q': -3.5, 'D': -3.5, 'N': -3.5, 'K': -3.9, 'R': -4.5,
}


def is_valid_sequence(sequence: str) -> bool:
    """
    Check if sequence contains only valid amino acids.
    
    Args:
        sequence: Peptide sequence
    
    Returns:
        True if valid, False otherwise
    """
    # TODO: Copilot will implement
    # Check all characters are in AMINO_ACIDS
    pass


def get_amino_acid_composition(sequence: str) -> dict:
    """
    Calculate amino acid composition.
    
    Args:
        sequence: Peptide sequence
    
    Returns:
        Dictionary with AA frequencies, e.g. {'A': 0.2, 'C': 0.1, ...}
    """
    # TODO: Copilot implementation
    pass
9. utils/visualization.py
Python

"""
Visualization utilities for peptides.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict
import numpy as np


def plot_release_curve(
    time: np.ndarray,
    release: np.ndarray,
    title: str = "Drug Release Profile"
) -> plt.Figure:
    """
    Plot drug release curve.
    
    Args:
        time: Time points (hours)
        release: Cumulative release (%)
        title: Plot title
    
    Returns:
        Matplotlib figure
    """
    # TODO: Copilot will create professional plot
    # Use seaborn style
    # Add grid, labels, legend
    pass


def plot_property_radar(
    properties: Dict[str, float],
    normalized: bool = True
) -> go.Figure:
    """
    Create radar chart for peptide properties.
    
    Args:
        properties: Dictionary of property values
        normalized: Whether to normalize to 0-1 scale
    
    Returns:
        Plotly figure
    
    Example properties:
    {
        'Solubility': 85,
        'Stability': 72,
        'Synthesizability': 90,
        'Novelty': 65,
        'CPP Potential': 40
    }
    """
    # TODO: Copilot implementation using plotly
    pass


def plot_sequence_logo(
    sequences: List[str],
    title: str = "Sequence Conservation"
) -> plt.Figure:
    """
    Create sequence logo plot showing conservation.
    
    Args:
        sequences: List of aligned sequences
        title: Plot title
    
    Returns:
        Matplotlib figure
    """
    # TODO: Copilot implementation
    # Calculate position-wise amino acid frequencies
    # Create stacked bar chart
    pass


def plot_property_distribution(
    peptides: List[Dict],
    property_name: str
) -> plt.Figure:
    """
    Plot distribution of a property across candidates.
    
    Args:
        peptides: List of peptide dictionaries
        property_name: Property to plot (e.g., 'molecular_weight')
    
    Returns:
        Matplotlib figure with histogram and KDE
    """
    # TODO: Copilot implementation
    pass


def visualize_structure_3d(
    pdb_string: str,
    width: int = 600,
    height: int = 400
) -> str:
    """
    Create 3D structure visualization HTML.
    
    Args:
        pdb_string: PDB format structure
        width: Viewer width in pixels
        height: Viewer height in pixels
    
    Returns:
        HTML string for embedding in Streamlit
    """
    # TODO: Copilot implementation using py3Dmol
    import py3Dmol
    
    # Create viewer
    # Add model
    # Set style (cartoon)
    # Return HTML
    pass
10. app.py (Streamlit主应用)
Python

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

# Import core modules
from core.generator import PeptideGenerator
from core.predictor import PropertyPredictor
from core.scorer import PeptideScorer
from utils.visualization import (
    plot_property_radar,
    plot_property_distribution,
    visualize_structure_3d
)
from utils.validators import validate_sequence_input


# Page configuration
st.set_page_config(
    page_title="PeptideForge - AI多肽设计",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def load_config():
    """Load configuration from config.yaml"""
    # TODO: Copilot will implement YAML loading
    pass


def init_session_state():
    """Initialize Streamlit session state variables"""
    if 'generated_peptides' not in st.session_state:
        st.session_state.generated_peptides = []
    if 'selected_peptide' not in st.session_state:
        st.session_state.selected_peptide = None
    # TODO: Add more state variables as needed


def render_sidebar():
    """
    Render sidebar with input controls.
    
    Returns:
        Dictionary of user inputs
    """
    st.sidebar.title("⚙️ 设计参数")
    
    # Input method selection
    input_method = st.sidebar.radio(
        "输入方式",
        ["模板序列突变", "随机生成", "靶向设计"]
    )
    
    inputs = {'method': input_method}
    
    if input_method == "模板序列突变":
        # TODO: Copilot will add template input controls
        # - Text input for template sequence
        # - Slider for number of candidates
        # - Slider for mutation rate
        pass
    
    elif input_method == "随机生成":
        # TODO: Random generation controls
        # - Slider for sequence length
        # - Number input for candidates
        pass
    
    elif input_method == "靶向设计":
        # TODO: Targeted design controls
        # - Select target property
        # - Input target value
        # - Sequence length
        pass
    
    # Common parameters
    st.sidebar.markdown("---")
    st.sidebar.subheader("筛选条件")
    
    # TODO: Add filtering options
    # - Min/max molecular weight
    # - Charge range
    # - Required properties checkboxes
    
    return inputs


def render_main_content(user_inputs):
    """
    Render main content area.
    
    Args:
        user_inputs: Dictionary from sidebar
    """
    st.title("🧬 PeptideForge - AI多肽设计平台")
    st.markdown("---")
    
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 序列设计",
        "📊 结果分析", 
        "🔬 3D结构",
        "📁 数据导出"
    ])
    
    with tab1:
        render_design_tab(user_inputs)
    
    with tab2:
        render_analysis_tab()
    
    with tab3:
        render_structure_tab()
    
    with tab4:
        render_export_tab()


def render_design_tab(user_inputs):
    """
    Render peptide design tab.
    
    Shows:
    - Input summary
    - Generate button
    - Progress bar
    - Results table
    """
    st.subheader("序列设计")
    
    # Display input summary
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("📋 当前设计参数：\n" + str(user_inputs))
    
    with col2:
        if st.button("🚀 开始生成", type="primary", use_container_width=True):
            generate_peptides(user_inputs)
    
    # Display results if available
    if st.session_state.generated_peptides:
        st.success(f"✅ 已生成 {len(st.session_state.generated_peptides)} 条候选序列")
        
        # TODO: Copilot will create results dataframe
        # Convert peptides to dataframe
        # Display with st.dataframe()
        # Add row selection
        pass


def generate_peptides(user_inputs):
    """
    Generate peptides based on user inputs.
    
    Updates st.session_state.generated_peptides
    """
    with st.spinner("正在生成序列..."):
        # TODO: Copilot implementation
        # 1. Initialize generator
        # 2. Call appropriate generation method
        # 3. Initialize predictor
        # 4. Predict properties for all candidates
        # 5. Initialize scorer
        # 6. Score and rank peptides
        # 7. Update session state
        pass


def render_analysis_tab():
    """
    Render analysis tab with visualizations.
    
    Shows:
    - Property distributions
    - Radar charts
    - Correlation heatmap
    """
    st.subheader("结果分析")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    # TODO: Copilot will create visualizations
    # 1. Extract properties from all peptides
    # 2. Create distribution plots
    # 3. Create radar chart for top peptides
    # 4. Show statistics table
    pass


def render_structure_tab():
    """
    Render 3D structure visualization tab.
    
    Shows:
    - Sequence selection dropdown
    - 3D viewer
    - Structure info
    """
    st.subheader("3D结构预测")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    # TODO: Copilot implementation
    # 1. Dropdown to select peptide
    # 2. Button to predict structure (call ESMFold API)
    # 3. Display 3D structure using py3Dmol
    # 4. Show structure metrics
    pass


def render_export_tab():
    """
    Render data export tab.
    
    Provides:
    - CSV download
    - FASTA download
    - Report generation
    """
    st.subheader("数据导出")
    
    if not st.session_state.generated_peptides:
        st.warning("⚠️ 请先在「序列设计」标签页生成候选序列")
        return
    
    # TODO: Copilot implementation
    # 1. Create downloadable CSV
    # 2. Create FASTA format
    # 3. Generate PDF report (optional)
    pass


def main():
    """Main application entry point"""
    # Load configuration
    config = load_config()
    
    # Initialize session state
    init_session_state()
    
    # Render UI
    user_inputs = render_sidebar()
    render_main_content(user_inputs)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center'>
            <p>🧬 PeptideForge v1.0 | 
            Made with ❤️ using Streamlit & ESM-2 | 
            <a href='https://github.com/yourusername/peptide-forge'>GitHub</a>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
11. data/known_peptides.csv
```csv
sequence,name,function,activity,reference
RRRRRRRR,Octaarginine,Cell-penetrating,High,Futaki2001
YGRKKRRQRRR,TAT,Cell-penetrating,High,Vives1997
KLALKLALKALKAALKLA,LL37-derived,Antimicrobial,Medium,Durr2006
GHRP,Growth Hormone Releasing Peptide,Hormone,High,Bowers1990
CYCLIC-RGD,Integrin binding,Targeting,High,Ruoslahti1996
KLVFF,Amyloid-beta fragment,Therapeutic,Medium,Tjernberg1996
```

### 12. data/amino_acid_props.json
```json
{
  "properties": {
    "molecular_weights": {
      "A": 89.09, "C": 121.15, "D": 133.10, "E": 147.13, "F": 165.19,
      "G": 75.07, "H": 155.15, "I": 131.17, "K": 146.19, "L": 131.17,
      "M": 149.21, "N": 132.12, "P": 115.13, "Q": 146.15, "R": 174.20,
      "S": 105.09, "T": 119.12, "V": 117.15, "W": 204.23, "Y": 181.19
    },
    "classifications": {
      "hydrophobic": ["A", "V", "I", "L", "M", "F", "W", "P"],
      "polar": ["S", "T", "N", "Q", "C"],
      "positive": ["K", "R", "H"],
      "negative": ["D", "E"],
      "aromatic": ["F", "Y", "W"]
    }
  }
}
```

### 13. utils/validators.py
```python
"""
Input validation utilities.
"""

import re
from typing import Tuple, Optional
from utils.amino_acids import AMINO_ACIDS


def validate_sequence_input(sequence: str) -> Tuple[bool, Optional[str]]:
    """
    Validate peptide sequence input.
    
    Args:
        sequence: Input sequence string
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid: (True, None)
        If invalid: (False, "Error description")
    
    Validation rules:
    - Only contains valid amino acids (ACDEFGHIKLMNPQRSTVWY)
    - Length between 2 and 100
    - No whitespace or special characters
    """
    # TODO: Copilot will implement validation logic
    pass


def validate_numeric_range(
    value: float,
    min_val: float,
    max_val: float,
    param_name: str
) -> Tuple[bool, Optional[str]]:
    """
    Validate numeric parameter is within range.
    
    Args:
        value: Value to check
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        param_name: Parameter name for error message
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # TODO: Copilot implementation
    pass


def sanitize_sequence(sequence: str) -> str:
    """
    Clean and standardize sequence input.
    
    Operations:
    - Convert to uppercase
    - Remove whitespace
    - Remove invalid characters
    
    Args:
        sequence: Raw input sequence
    
    Returns:
        Cleaned sequence string
    """
    # TODO: Copilot implementation
    pass
```

### 14. models/config.py
```python
"""
Configuration data models.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ModelConfig:
    """ESM-2 model configuration."""
    name: str = "facebook/esm2_t30_150M_UR50D"
    device: str = "cpu"  # Will auto-detect CUDA
    precision: str = "fp32"
    batch_size: int = 16


@dataclass
class GenerationConfig:
    """Peptide generation parameters."""
    default_num_candidates: int = 100
    max_sequence_length: int = 50
    min_sequence_length: int = 5
    mutation_rate: float = 0.3
    max_mutations_per_sequence: int = 3


@dataclass
class ScoringConfig:
    """Scoring weights configuration."""
    weights: Dict[str, float] = field(default_factory=lambda: {
        'solubility': 0.3,
        'stability': 0.3,
        'synthesizability': 0.2,
        'novelty': 0.2
    })


@dataclass
class AppConfig:
    """Main application configuration."""
    model: ModelConfig = field(default_factory=ModelConfig)
    generation: GenerationConfig = field(default_factory=GenerationConfig)
    scoring: ScoringConfig = field(default_factory=ScoringConfig)
    
    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'AppConfig':
        """Load configuration from YAML file."""
        # TODO: Copilot will implement YAML loading
        pass
```

### 15. .env.example
```bash
# Environment variables template
# Copy this to .env and fill in your values

# Optional: Hugging Face API token for model downloads
HF_TOKEN=your_huggingface_token_here

# Optional: ESMFold API endpoint for structure prediction
ESMFOLD_API_URL=https://api.esmatlas.com/foldSequence/v1/pdb/

# App settings
DEBUG=False
LOG_LEVEL=INFO

# Model cache directory
MODEL_CACHE_DIR=./models_cache
```

### 16. README.md
```markdown
# 🧬 PeptideForge - AI驱动的多肽药物设计平台

基于ESM-2蛋白质语言模型的智能多肽药物序列设计与性质预测平台。

## 🌟 核心功能

- **🎯 智能序列设计**: 基于模板突变、随机生成或靶向设计
- **📊 性质预测**: 溶解度、稳定性、可合成性等多维度评估
- **🏆 智能评分**: 多目标加权评分系统
- **📈 可视化分析**: 性质分布、雷达图、3D结构展示
- **💾 数据导出**: CSV、FASTA格式导出

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 8GB+ RAM (16GB推荐)
- GPU可选（CPU模式同样可用）

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/yourusername/peptide-forge.git
cd peptide-forge
```

2. **创建虚拟环境**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **运行应用**
```bash
streamlit run app.py
```

5. **访问界面**
浏览器自动打开 `http://localhost:8501`

## 📖 使用指南

### 1. 模板序列突变
适合基于已知活性肽进行优化：
- 输入模板序列（如：`YGRKKRRQRRR`）
- 设置候选数量和突变率
- 点击"开始生成"

### 2. 随机生成
探索新颖序列：
- 设置序列长度
- 设置生成数量
- 系统自动生成并评分

### 3. 靶向设计
针对特定性质优化：
- 选择目标性质（电荷、疏水性等）
- 设置目标值
- 生成符合要求的候选序列

## 🧪 示例案例

### 示例1: 细胞穿透肽设计
```python
模板: YGRKKRRQRRR (TAT peptide)
候选数: 100
突变率: 0.3
→ 生成高阳离子性CPP变体
```

### 示例2: 抗菌肽优化
```python
模板: KLALKLALKALKAALKLA
长度: 15-20
目标: 高两亲性
→ 优化抗菌活性
```

## 📊 技术架构

```
用户输入 → 序列生成器 → 性质预测器 → 评分系统 → 结果展示
                ↓
         ESM-2嵌入提取（可选）
```

## 🔬 算法说明

### 性质预测
使用`peptides`库计算：
- 分子量、电荷、等电点
- 疏水性、不稳定性指数
- 脂肪族指数、芳香性

### 评分系统
多目标加权评分：
```
总分 = 0.3×溶解度 + 0.3×稳定性 + 0.2×可合成性 + 0.2×新颖性
```

## 📁 项目结构

见上方完整目录树

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 👥 作者

- 开发团队: [Your Team]
- 联系方式: [Email]

## 🙏 致谢

- ESM-2: Meta AI Research
- peptides: Python peptide analysis library
- Streamlit: Web app framework
```

### 17. tests/test_generator.py
```python
"""
Unit tests for PeptideGenerator.
"""

import unittest
from core.generator import PeptideGenerator
from utils.amino_acids import AMINO_ACIDS


class TestPeptideGenerator(unittest.TestCase):
    """Test cases for sequence generation."""
    
    def setUp(self):
        """Initialize generator with fixed seed."""
        self.generator = PeptideGenerator(seed=42)
    
    def test_generate_from_template_basic(self):
        """Test basic template mutation."""
        template = "ALAKAA"
        candidates = self.generator.generate_from_template(
            template=template,
            num_candidates=10,
            mutation_rate=0.3
        )
        
        # Check number of candidates
        self.assertEqual(len(candidates), 10)
        
        # Check all have same length as template
        for peptide in candidates:
            self.assertEqual(len(peptide.sequence), len(template))
        
        # Check all contain only valid amino acids
        for peptide in candidates:
            for aa in peptide.sequence:
                self.assertIn(aa, AMINO_ACIDS)
    
    def test_generate_random(self):
        """Test random sequence generation."""
        sequences = self.generator.generate_random(
            length=10,
            num_sequences=20
        )
        
        self.assertEqual(len(sequences), 20)
        
        for peptide in sequences:
            self.assertEqual(len(peptide.sequence), 10)
    
    def test_no_duplicates(self):
        """Test that generator avoids duplicate sequences."""
        template = "AAA"
        candidates = self.generator.generate_from_template(
            template=template,
            num_candidates=100,
            mutation_rate=0.5
        )
        
        sequences = [p.sequence for p in candidates]
        unique_sequences = set(sequences)
        
        # Should have many unique sequences
        self.assertGreater(len(unique_sequences), 50)


if __name__ == '__main__':
    unittest.main()
```

### 18. tests/test_predictor.py
```python
"""
Unit tests for PropertyPredictor.
"""

import unittest
from core.predictor import PropertyPredictor


class TestPropertyPredictor(unittest.TestCase):
    """Test cases for property prediction."""
    
    def setUp(self):
        """Initialize predictor."""
        self.predictor = PropertyPredictor()
    
    def test_predict_basic_properties(self):
        """Test basic property prediction."""
        sequence = "ALAKAA"
        properties = self.predictor.predict_all_properties(sequence)
        
        # Check all required properties are present
        required = [
            'molecular_weight',
            'charge',
            'hydrophobicity',
            'isoelectric_point'
        ]
        
        for prop in required:
            self.assertIn(prop, properties)
            self.assertIsInstance(properties[prop], (int, float))
    
    def test_molecular_weight_calculation(self):
        """Test molecular weight calculation accuracy."""
        # Alanine pentapeptide: 5*89.09 - 4*18.01 = 373.41
        sequence = "AAAAA"
        properties = self.predictor.predict_all_properties(sequence)
        
        expected_mw = 373.41
        actual_mw = properties['molecular_weight']
        
        self.assertAlmostEqual(actual_mw, expected_mw, delta=1.0)
    
    def test_solubility_prediction(self):
        """Test solubility prediction."""
        # Highly charged sequence should be soluble
        sequence = "KKKKKK"
        result = self.predictor.predict_solubility(sequence)
        
        self.assertIn('solubility_score', result)
        self.assertIn('prediction', result)
        self.assertIn(result['prediction'], ['High', 'Medium', 'Low'])


if __name__ == '__main__':
    unittest.main()
```

### 19. notebooks/validation.ipynb
```json
{
  "cells": [
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "# PeptideForge 验证笔记本\n",
        "用于验证核心功能和算法准确性"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": null,
      "metadata": {},
      "outputs": [],
      "source": [
        "import sys\n",
        "sys.path.append('..')\n",
        "\n",
        "from core.generator import PeptideGenerator\n",
        "from core.predictor import PropertyPredictor\n",
        "from core.scorer import PeptideScorer\n",
        "import pandas as pd"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "## 1. 测试序列生成器"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": null,
      "metadata": {},
      "outputs": [],
      "source": [
        "generator = PeptideGenerator(seed=42)\n",
        "template = \"YGRKKRRQRRR\"  # TAT peptide\n",
        "\n",
        "candidates = generator.generate_from_template(\n",
        "    template=template,\n",
        "    num_candidates=50,\n",
        "    mutation_rate=0.3\n",
        ")\n",
        "\n",
        "print(f\"生成了 {len(candidates)} 条候选序列\")\n",
        "for i, peptide in enumerate(candidates[:5]):\n",
        "    print(f\"{i+1}. {peptide.sequence}\")"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "## 2. 测试性质预测"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": null,
      "metadata": {},
      "outputs": [],
      "source": [
        "predictor = PropertyPredictor()\n",
        "\n",
        "test_sequence = \"ALAKAAKALAKAA\"\n",
        "properties = predictor.predict_all_properties(test_sequence)\n",
        "\n",
        "pd.DataFrame([properties])"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "## 3. 测试评分系统"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": null,
      "metadata": {},
      "outputs": [],
      "source": [
        "scorer = PeptideScorer()\n",
        "\n",
        "# 对所有候选序列评分\n",
        "for peptide in candidates:\n",
        "    score = scorer.score_peptide(peptide)\n",
        "    peptide.score = score\n",
        "\n",
        "# 排序\n",
        "top_peptides = scorer.rank_peptides(candidates, top_k=10)\n",
        "\n",
        "print(\"Top 10 候选序列:\")\n",
        "for i, peptide in enumerate(top_peptides):\n",
        "    print(f\"{i+1}. {peptide.sequence} (分数: {peptide.score:.2f})\")"
      ]
    }
  ],
  "metadata": {
    "kernelspec": {
      "display_name": "Python 3",
      "language": "python",
      "name": "python3"
    }
  },
  "nbformat": 4,
  "nbformat_minor": 4
}
```

## 🎯 开发计划

### 阶段1: 核心功能（第1天）
- [x] 项目结构搭建
- [ ] `models/peptide.py` 实现
- [ ] `utils/amino_acids.py` 实现
- [ ] `core/generator.py` 实现
- [ ] 基础测试

### 阶段2: 预测与评分（第2天）
- [ ] `core/predictor.py` 实现
- [ ] `core/scorer.py` 实现
- [ ] `utils/validators.py` 实现
- [ ] 集成测试

### 阶段3: UI开发（第3天）
- [ ] `app.py` 基础框架
- [ ] 序列设计标签页
- [ ] 结果分析标签页
- [ ] `utils/visualization.py` 实现

### 阶段4: 高级功能（第4天）
- [ ] `core/embedder.py` (可选)
- [ ] 3D结构预测集成
- [ ] 数据导出功能
- [ ] 性能优化

### 阶段5: 完善与测试
- [ ] 完整测试覆盖
- [ ] 文档完善
- [ ] 示例数据准备
- [ ] Bug修复

## 📌 注意事项

1. **ESM-2模型**: 首次运行会下载~500MB模型，需网络连接
2. **GPU支持**: 如果有CUDA GPU，自动加速；否则使用CPU
3. **性能**: CPU模式下嵌入提取较慢，可禁用该功能
4. **依赖版本**: 已锁定版本号，避免兼容性问题

## 🔧 故障排除

### 问题1: torch安装失败
```bash
# 使用清华镜像
pip install torch -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2: Streamlit端口占用
```bash
streamlit run app.py --server.port 8502
```

### 问题3: 内存不足
减少批处理大小，编辑 `config.yaml`:
```yaml
model:
  batch_size: 4  # 从16改为4
```

---

## ✅ Spec完整性检查清单

- [x] 项目概览和目标
- [x] 完整目录结构
- [x] 所有依赖包列表
- [x] 配置文件规范
- [x] 核心模块详细Spec
- [x] 工具函数Spec
- [x] 数据文件格式
- [x] 测试文件框架
- [x] README文档
- [x] 环境变量模板
- [x] 开发计划
- [x] 故障排除指南

**状态**: ✅ Spec已完善，可以开始开发！



