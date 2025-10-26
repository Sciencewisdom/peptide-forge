"""
Input validation utilities.
"""

import re
from typing import Tuple, Optional
from .amino_acids import AMINO_ACIDS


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
    if not sequence:
        return False, "序列不能为空"
    
    # Remove whitespace
    sequence = sequence.strip().upper()
    
    # Check length
    if len(sequence) < 2:
        return False, "序列长度至少为2个氨基酸"
    
    if len(sequence) > 100:
        return False, "序列长度不能超过100个氨基酸"
    
    # Check for invalid characters
    invalid_chars = set()
    for char in sequence:
        if char not in AMINO_ACIDS:
            invalid_chars.add(char)
    
    if invalid_chars:
        return False, f"包含无效字符: {', '.join(sorted(invalid_chars))}"
    
    return True, None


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
    if value < min_val or value > max_val:
        return False, f"{param_name}必须在 {min_val} 到 {max_val} 之间"
    return True, None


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
    if not sequence:
        return ""
    
    # Convert to uppercase and remove whitespace
    sequence = sequence.upper().replace(" ", "").replace("\n", "").replace("\t", "")
    
    # Keep only valid amino acids
    cleaned = ''.join(char for char in sequence if char in AMINO_ACIDS)
    
    return cleaned


def validate_mutation_rate(rate: float) -> Tuple[bool, Optional[str]]:
    """
    Validate mutation rate parameter.
    
    Args:
        rate: Mutation rate (0-1)
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    return validate_numeric_range(rate, 0.0, 1.0, "突变率")


def validate_candidates_count(count: int) -> Tuple[bool, Optional[str]]:
    """
    Validate number of candidates to generate.
    
    Args:
        count: Number of candidates
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(count, int) or count < 1:
        return False, "候选数量必须是正整数"
    
    if count > 1000:
        return False, "候选数量不能超过1000"
    
    return True, None
