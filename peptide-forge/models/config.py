"""
Configuration data models.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import yaml
from pathlib import Path


@dataclass
class ModelConfig:
    """ESM-2 model configuration."""
    name: str = "facebook/esm2_t30_150M_UR50D"
    device: str = "cpu"  # Will auto-detect CUDA
    precision: str = "fp32"
    batch_size: int = 16
    enabled: bool = False  # ESM-2功能默认关闭


@dataclass
class GenerationConfig:
    """Peptide generation parameters."""
    default_num_candidates: int = 100
    max_sequence_length: int = 50
    min_sequence_length: int = 5
    mutation_rate: float = 0.3
    max_mutations_per_sequence: int = 3


@dataclass
class PropertyThresholds:
    """Property threshold values."""
    solubility_charge_min: float = -2.0
    solubility_charge_max: float = 2.0
    stability_index_max: float = 40.0
    max_molecular_weight: float = 3000.0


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
class UIConfig:
    """UI configuration."""
    title: str = "🧬 PeptideForge - AI多肽设计平台"
    page_icon: str = "🧬"
    layout: str = "wide"
    theme: str = "light"


@dataclass
class AppConfig:
    """Main application configuration."""
    model: ModelConfig = field(default_factory=ModelConfig)
    generation: GenerationConfig = field(default_factory=GenerationConfig)
    scoring: ScoringConfig = field(default_factory=ScoringConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    property_thresholds: PropertyThresholds = field(default_factory=PropertyThresholds)
    
    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'AppConfig':
        """
        Load configuration from YAML file.
        
        Args:
            yaml_path: Path to config.yaml
        
        Returns:
            AppConfig instance
        """
        path = Path(yaml_path)
        if not path.exists():
            print(f"Warning: Config file {yaml_path} not found, using defaults")
            return cls()
        
        with open(path, 'r', encoding='utf-8') as f:
            config_dict = yaml.safe_load(f)
        
        # Parse model config
        model_dict = config_dict.get('model', {})
        model = ModelConfig(
            name=model_dict.get('name', ModelConfig.name),
            device=model_dict.get('device', ModelConfig.device),
            precision=model_dict.get('precision', ModelConfig.precision),
            batch_size=model_dict.get('batch_size', ModelConfig.batch_size),
            enabled=model_dict.get('enabled', ModelConfig.enabled)
        )
        
        # Parse generation config
        gen_dict = config_dict.get('generation', {})
        generation = GenerationConfig(
            default_num_candidates=gen_dict.get('default_num_candidates', 100),
            max_sequence_length=gen_dict.get('max_sequence_length', 50),
            min_sequence_length=gen_dict.get('min_sequence_length', 5),
            mutation_rate=gen_dict.get('mutation_rate', 0.3),
            max_mutations_per_sequence=gen_dict.get('max_mutations_per_sequence', 3)
        )
        
        # Parse scoring config
        scoring_dict = config_dict.get('scoring', {})
        scoring = ScoringConfig(
            weights=scoring_dict.get('weights', ScoringConfig().weights)
        )
        
        # Parse UI config
        ui_dict = config_dict.get('ui', {})
        ui = UIConfig(
            title=ui_dict.get('title', UIConfig.title),
            page_icon=ui_dict.get('page_icon', UIConfig.page_icon),
            layout=ui_dict.get('layout', UIConfig.layout),
            theme=ui_dict.get('theme', UIConfig.theme)
        )
        
        # Parse property thresholds
        prop_dict = config_dict.get('properties', {}).get('thresholds', {})
        property_thresholds = PropertyThresholds(
            solubility_charge_min=prop_dict.get('solubility_charge_min', -2.0),
            solubility_charge_max=prop_dict.get('solubility_charge_max', 2.0),
            stability_index_max=prop_dict.get('stability_index_max', 40.0),
            max_molecular_weight=prop_dict.get('max_molecular_weight', 3000.0)
        )
        
        return cls(
            model=model,
            generation=generation,
            scoring=scoring,
            ui=ui,
            property_thresholds=property_thresholds
        )
    
    def save_yaml(self, yaml_path: str):
        """
        Save configuration to YAML file.
        
        Args:
            yaml_path: Path to save config.yaml
        """
        config_dict = {
            'model': {
                'name': self.model.name,
                'device': self.model.device,
                'precision': self.model.precision,
                'batch_size': self.model.batch_size,
                'enabled': self.model.enabled
            },
            'generation': {
                'default_num_candidates': self.generation.default_num_candidates,
                'max_sequence_length': self.generation.max_sequence_length,
                'min_sequence_length': self.generation.min_sequence_length,
                'mutation_rate': self.generation.mutation_rate,
                'max_mutations_per_sequence': self.generation.max_mutations_per_sequence
            },
            'scoring': {
                'weights': self.scoring.weights
            },
            'ui': {
                'title': self.ui.title,
                'page_icon': self.ui.page_icon,
                'layout': self.ui.layout,
                'theme': self.ui.theme
            },
            'properties': {
                'thresholds': {
                    'solubility_charge_min': self.property_thresholds.solubility_charge_min,
                    'solubility_charge_max': self.property_thresholds.solubility_charge_max,
                    'stability_index_max': self.property_thresholds.stability_index_max,
                    'max_molecular_weight': self.property_thresholds.max_molecular_weight
                }
            }
        }
        
        with open(yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
