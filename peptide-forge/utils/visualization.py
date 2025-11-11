"""
Visualization utilities for peptides.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict, Optional
import numpy as np

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)


def plot_property_distribution(
    peptides_data: List[Dict],
    property_name: str,
    title: Optional[str] = None
) -> plt.Figure:
    """
    Plot distribution of a property across candidates.
    
    Args:
        peptides_data: List of peptide dictionaries
        property_name: Property to plot (e.g., 'molecular_weight')
        title: Optional custom title
    
    Returns:
        Matplotlib figure with histogram and KDE
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Extract property values
    values = [p.get(property_name, 0) for p in peptides_data if property_name in p]
    
    if not values:
        ax.text(0.5, 0.5, f'No data for {property_name}', 
                ha='center', va='center', fontsize=14)
        return fig
    
    # Plot histogram with KDE
    sns.histplot(values, kde=True, ax=ax, color='#4A90E2', bins=20)
    
    # Add mean line
    mean_val = np.mean(values)
    ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, 
               label=f'Mean: {mean_val:.2f}')
    
    # Labels
    if title is None:
        title = f'{property_name.replace("_", " ").title()} Distribution'
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(property_name.replace("_", " ").title(), fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.legend()
    
    plt.tight_layout()
    return fig


def plot_property_radar(
    properties: Dict[str, float],
    normalized: bool = True,
    title: str = "Peptide Property Radar"
) -> go.Figure:
    """
    Create radar chart for peptide properties.
    
    Args:
        properties: Dictionary of property values
        normalized: Whether to normalize to 0-1 scale
        title: Chart title
    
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
    categories = list(properties.keys())
    values = list(properties.values())
    
    # Normalize if needed
    if normalized:
        max_val = max(values) if values else 1
        values = [v / max_val * 100 for v in values]
    
    # Close the plot
    values += [values[0]]
    categories += [categories[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(74, 144, 226, 0.3)',
        line=dict(color='#4A90E2', width=2),
        name='Scores'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        showlegend=False,
        title=dict(
            text=title,
            font=dict(size=16, family='Arial')
        ),
        height=500
    )
    
    return fig


def plot_scatter_2d(
    peptides_data: List[Dict],
    x_property: str,
    y_property: str,
    color_property: Optional[str] = None,
    title: Optional[str] = None
) -> go.Figure:
    """
    Create 2D scatter plot of two properties.
    
    Args:
        peptides_data: List of peptide dictionaries
        x_property: Property for X-axis
        y_property: Property for Y-axis
        color_property: Property for color coding (optional)
        title: Optional custom title
    
    Returns:
        Plotly figure
    """
    df = pd.DataFrame(peptides_data)
    
    if x_property not in df.columns or y_property not in df.columns:
        return go.Figure().add_annotation(
            text=f"Missing properties: {x_property} or {y_property}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
    
    if color_property and color_property in df.columns:
        fig = go.Figure(data=go.Scatter(
            x=df[x_property],
            y=df[y_property],
            mode='markers',
            marker=dict(
                size=10,
                color=df[color_property],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title=color_property.replace('_', ' ').title())
            ),
            text=df.get('sequence', [''] * len(df)),
            hovertemplate=
                f'<b>{x_property}</b>: %{{x:.2f}}<br>' +
                f'<b>{y_property}</b>: %{{y:.2f}}<br>' +
                f'<b>{color_property}</b>: %{{marker.color:.2f}}<br>' +
                '<b>Sequence</b>: %{text}<extra></extra>'
        ))
    else:
        fig = go.Figure(data=go.Scatter(
            x=df[x_property],
            y=df[y_property],
            mode='markers',
            marker=dict(size=10, color='#4A90E2'),
            text=df.get('sequence', [''] * len(df)),
            hovertemplate=
                f'<b>{x_property}</b>: %{{x:.2f}}<br>' +
                f'<b>{y_property}</b>: %{{y:.2f}}<br>' +
                '<b>Sequence</b>: %{text}<extra></extra>'
        ))
    
    if title is None:
        title = f'{y_property.replace("_", " ").title()} vs {x_property.replace("_", " ").title()}'
    
    fig.update_layout(
        title=title,
        xaxis_title=x_property.replace("_", " ").title(),
        yaxis_title=y_property.replace("_", " ").title(),
        hovermode='closest',
        height=600
    )
    
    return fig


def plot_score_comparison(
    peptides_data: List[Dict],
    top_n: int = 10,
    score_col: str = 'score'
) -> plt.Figure:
    """
    Create bar chart comparing scores of top peptides.
    
    Args:
        peptides_data: List of peptide dictionaries
        top_n: Number of top peptides to show
        score_col: Column name for scores
    
    Returns:
        Matplotlib figure
    """
    # Sort by score
    sorted_data = sorted(peptides_data, key=lambda x: x.get(score_col, 0), reverse=True)
    top_data = sorted_data[:top_n]
    
    sequences = [p.get('sequence', f'Peptide {i+1}')[:15] + '...' 
                 if len(p.get('sequence', '')) > 15 
                 else p.get('sequence', f'Peptide {i+1}')
                 for i, p in enumerate(top_data)]
    scores = [p.get(score_col, 0) for p in top_data]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars = ax.barh(range(len(sequences)), scores, color='#4A90E2')
    
    # Color the top 3
    if len(bars) > 0:
        bars[0].set_color('#FFD700')  # Gold
    if len(bars) > 1:
        bars[1].set_color('#C0C0C0')  # Silver
    if len(bars) > 2:
        bars[2].set_color('#CD7F32')  # Bronze
    
    ax.set_yticks(range(len(sequences)))
    ax.set_yticklabels(sequences)
    ax.invert_yaxis()
    
    ax.set_xlabel('Score', fontsize=12)
    ax.set_title(f'Top {top_n} Peptide Candidates', fontsize=14, fontweight='bold')
    
    # Add score labels
    for i, (seq, score) in enumerate(zip(sequences, scores)):
        ax.text(score + 1, i, f'{score:.1f}', va='center', fontsize=10)
    
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(
    peptides_data: List[Dict],
    properties: Optional[List[str]] = None
) -> plt.Figure:
    """
    Create correlation heatmap between properties.
    
    Args:
        peptides_data: List of peptide dictionaries
        properties: List of properties to include (None = all numeric)
    
    Returns:
        Matplotlib figure
    """
    df = pd.DataFrame(peptides_data)
    
    # Select numeric columns
    if properties:
        numeric_cols = [col for col in properties if col in df.columns]
    else:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_cols) < 2:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.text(0.5, 0.5, 'Not enough numeric properties for correlation', 
                ha='center', va='center', fontsize=14)
        return fig
    
    # Calculate correlation
    corr = df[numeric_cols].corr()
    
    # Plot
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, ax=ax,
                cbar_kws={'label': 'Correlation'})
    
    ax.set_title('Property Correlation Matrix', fontsize=14, fontweight='bold')
    plt.tight_layout()
    return fig


def plot_amino_acid_composition(sequence: str) -> plt.Figure:
    """
    Plot amino acid composition of a sequence.
    
    Args:
        sequence: Peptide sequence
    
    Returns:
        Matplotlib figure
    """
    from utils.amino_acids import AMINO_ACIDS
    
    sequence = sequence.upper()
    composition = {}
    
    for aa in AMINO_ACIDS:
        count = sequence.count(aa)
        if count > 0:
            composition[aa] = count
    
    # Sort by frequency
    sorted_comp = dict(sorted(composition.items(), key=lambda x: x[1], reverse=True))
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars = ax.bar(sorted_comp.keys(), sorted_comp.values(), color='#4A90E2')
    
    # Color by type
    from utils.amino_acids import AA_PROPERTIES
    for bar, aa in zip(bars, sorted_comp.keys()):
        if AA_PROPERTIES[aa]['hydrophobic']:
            bar.set_color('#FF6B6B')  # Red for hydrophobic
        elif AA_PROPERTIES[aa]['charge'] > 0:
            bar.set_color('#4ECDC4')  # Cyan for positive
        elif AA_PROPERTIES[aa]['charge'] < 0:
            bar.set_color('#FFD93D')  # Yellow for negative
        else:
            bar.set_color('#95E1D3')  # Green for polar
    
    ax.set_xlabel('Amino Acid', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title(f'Amino Acid Composition: {sequence}', fontsize=14, fontweight='bold')
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#FF6B6B', label='Hydrophobic'),
        Patch(facecolor='#4ECDC4', label='Positive'),
        Patch(facecolor='#FFD93D', label='Negative'),
        Patch(facecolor='#95E1D3', label='Polar/Other')
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout()
    return fig


def visualize_structure_3d(pdb_string: str, width: int = 600, height: int = 400) -> str:
    """
    Create 3D structure visualization HTML.
    
    Args:
        pdb_string: PDB format structure
        width: Viewer width in pixels
        height: Viewer height in pixels
    
    Returns:
        HTML string for embedding in Streamlit
    """
    try:
        import py3Dmol
        
        view = py3Dmol.view(width=width, height=height)
        view.addModel(pdb_string, 'pdb')
        view.setStyle({'cartoon': {'color': 'spectrum'}})
        view.zoomTo()
        
        return view._make_html()
    except ImportError:
        return f"<div style='padding: 20px; background: #f0f0f0; border-radius: 5px;'>3D visualization requires py3Dmol. Install with: pip install py3Dmol</div>"
    except Exception as e:
        return f"<div style='padding: 20px; background: #ffebee; border-radius: 5px;'>Error rendering structure: {str(e)}</div>"


def plot_helical_wheel(
    sequence: str,
    start: int = 0,
    end: Optional[int] = None,
    title: Optional[str] = None
) -> go.Figure:
    """
    Plot helical wheel diagram showing amphipathicity.
    
    Args:
        sequence: Peptide sequence
        start: Start position in sequence
        end: End position (None = full sequence)
        title: Optional title
        
    Returns:
        Plotly figure
    """
    if end is None:
        end = len(sequence)
    
    helix_seq = sequence[start:end]
    
    # Hydrophobicity scale (Kyte-Doolittle)
    hydrophobicity = {
        'I': 4.5, 'V': 4.2, 'L': 3.8, 'F': 2.8, 'C': 2.5,
        'M': 1.9, 'A': 1.8, 'G': -0.4, 'T': -0.7, 'W': -0.9,
        'S': -0.8, 'Y': -1.3, 'P': -1.6, 'H': -3.2, 'E': -3.5,
        'Q': -3.5, 'D': -3.5, 'N': -3.5, 'K': -3.9, 'R': -4.5
    }
    
    # Charge
    charge = {
        'K': 1, 'R': 1, 'H': 0.5,
        'D': -1, 'E': -1
    }
    
    fig = go.Figure()
    
    # α-helix angle (100 degrees per residue)
    angle_per_residue = 100
    
    for i, aa in enumerate(helix_seq):
        theta = np.radians(i * angle_per_residue)
        x = np.cos(theta)
        y = np.sin(theta)
        
        # Color by hydrophobicity
        h_value = hydrophobicity.get(aa, 0.0)
        if h_value > 1.0:
            color = '#3498db'  # Blue for hydrophobic
        elif h_value < -1.0:
            color = '#e74c3c'  # Red for hydrophilic
        else:
            color = '#95a5a6'  # Gray for neutral
        
        # Size by charge
        c_value = charge.get(aa, 0)
        size = 25 + abs(c_value) * 15
        
        # Add marker
        fig.add_trace(go.Scatter(
            x=[x],
            y=[y],
            mode='markers+text',
            marker=dict(
                size=size,
                color=color,
                opacity=0.7,
                line=dict(color='white', width=2)
            ),
            text=aa,
            textposition='middle center',
            textfont=dict(
                size=12,
                color='white' if h_value > 0 else 'black',
                family='monospace'
            ),
            name=aa,
            showlegend=False,
            hovertemplate=(
                f'<b>{aa}</b><br>'
                f'位置: {i+start+1}<br>'
                f'疏水性: {h_value:.2f}<br>'
                f'电荷: {c_value}<br>'
                '<extra></extra>'
            )
        ))
        
        # Add position number
        label_x = x * 1.3
        label_y = y * 1.3
        fig.add_annotation(
            x=label_x,
            y=label_y,
            text=str(i + 1),
            showarrow=False,
            font=dict(size=9, color='gray')
        )
    
    # Add separating line (hydrophobic/hydrophilic face)
    fig.add_shape(
        type="line",
        x0=-1.5, y0=0, x1=1.5, y1=0,
        line=dict(color="gray", width=1, dash="dash"),
        opacity=0.5
    )
    
    # Update layout
    plot_title = title or f'螺旋轮图: {helix_seq}'
    fig.update_layout(
        title=plot_title,
        xaxis=dict(
            scaleanchor="y",
            scaleratio=1,
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[-1.6, 1.6]
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[-1.6, 1.6]
        ),
        height=500,
        width=500,
        plot_bgcolor='rgba(245, 245, 245, 0.5)',
        annotations=[
            dict(
                x=0,
                y=-1.5,
                text='🔵 疏水性  🔴 亲水性',
                showarrow=False,
                font=dict(size=10)
            )
        ]
    )
    
    return fig


def plot_alignment_comparison(
    seq1: str,
    seq2: str,
    name1: str = "Query",
    name2: str = "Known"
) -> go.Figure:
    """
    Visualize sequence alignment with color-coding.
    
    Args:
        seq1: First sequence
        seq2: Second sequence
        name1: Name for first sequence
        name2: Name for second sequence
        
    Returns:
        Plotly figure
    """
    fig = go.Figure()
    
    # Determine alignment (simple character-by-character)
    max_len = max(len(seq1), len(seq2))
    seq1_padded = seq1.ljust(max_len, '-')
    seq2_padded = seq2.ljust(max_len, '-')
    
    # Color arrays
    colors1 = []
    colors2 = []
    match_symbols = []
    
    for a, b in zip(seq1_padded, seq2_padded):
        if a == '-' or b == '-':
            colors1.append('#cccccc')
            colors2.append('#cccccc')
            match_symbols.append(' ')
        elif a == b:
            colors1.append('#2ecc71')
            colors2.append('#2ecc71')
            match_symbols.append('|')
        else:
            colors1.append('#e74c3c')
            colors2.append('#e74c3c')
            match_symbols.append(' ')
    
    # Plot sequence 1
    for i, (aa, color) in enumerate(zip(seq1_padded, colors1)):
        fig.add_trace(go.Scatter(
            x=[i],
            y=[2],
            mode='text',
            text=aa,
            textfont=dict(size=14, color=color, family='monospace'),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Plot matches
    for i, symbol in enumerate(match_symbols):
        fig.add_trace(go.Scatter(
            x=[i],
            y=[1],
            mode='text',
            text=symbol,
            textfont=dict(size=12, color='#34495e', family='monospace'),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Plot sequence 2
    for i, (aa, color) in enumerate(zip(seq2_padded, colors2)):
        fig.add_trace(go.Scatter(
            x=[i],
            y=[0],
            mode='text',
            text=aa,
            textfont=dict(size=14, color=color, family='monospace'),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Update layout
    fig.update_layout(
        title=f'序列比对: {name1} vs {name2}',
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=[-1, max_len]
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            tickmode='array',
            tickvals=[2, 1, 0],
            ticktext=[name1, '', name2],
            range=[-0.5, 2.5]
        ),
        height=200,
        plot_bgcolor='white',
        margin=dict(l=100, r=20, t=50, b=20)
    )
    
    return fig
