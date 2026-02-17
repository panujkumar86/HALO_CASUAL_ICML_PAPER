"""Tests for causal discovery algorithms"""
import pytest
import numpy as np
from src.algorithms.pc_algorithm import PCAlgorithm
from src.algorithms.ges_algorithm import GESAlgorithm


@pytest.fixture
def sample_data():
    """Generate sample data for testing"""
    np.random.seed(42)
    n_samples = 100
    
    # Simple linear causal model: X1 -> X2 -> X3
    X1 = np.random.randn(n_samples)
    X2 = 0.8 * X1 + np.random.randn(n_samples) * 0.3
    X3 = 0.7 * X2 + np.random.randn(n_samples) * 0.3
    
    data = np.column_stack([X1, X2, X3])
    return data


@pytest.fixture
def true_graph():
    """True causal graph for sample data"""
    graph = np.array([
        [0, 1, 0],
        [0, 0, 1],
        [0, 0, 0]
    ])
    return graph


class TestPCAlgorithm:
    """Test PC algorithm"""
    
    def test_initialization(self):
        """Test PC algorithm initialization"""
        pc = PCAlgorithm(alpha=0.05)
        assert pc.name == "PC"
        assert pc.alpha == 0.05
    
    def test_fit(self, sample_data):
        """Test PC algorithm fit"""
        pc = PCAlgorithm(alpha=0.05)
        result = pc.fit_with_monitoring(sample_data)
        
        assert "graph" in result
        assert "execution_time" in result
        assert result["graph"].shape == (3, 3)
        assert result["execution_time"] > 0
    
    def test_invalid_input(self):
        """Test PC algorithm with invalid input"""
        pc = PCAlgorithm()
        
        with pytest.raises(TypeError):
            pc.fit_with_monitoring("invalid")
        
        with pytest.raises(ValueError):
            pc.fit_with_monitoring(np.array([1, 2, 3]))


class TestGESAlgorithm:
    """Test GES algorithm"""
    
    def test_initialization(self):
        """Test GES algorithm initialization"""
        ges = GESAlgorithm()
        assert ges.name == "GES"
    
    def test_fit(self, sample_data):
        """Test GES algorithm fit"""
        ges = GESAlgorithm()
        result = ges.fit_with_monitoring(sample_data)
        
        assert "graph" in result
        assert "execution_time" in result
        assert result["graph"].shape == (3, 3)


class TestAlgorithmComparison:
    """Compare different algorithms"""
    
    def test_pc_vs_ges(self, sample_data):
        """Compare PC and GES on same data"""
        pc = PCAlgorithm(alpha=0.05)
        ges = GESAlgorithm()
        
        pc_result = pc.fit_with_monitoring(sample_data)
        ges_result = ges.fit_with_monitoring(sample_data)
        
        # Both should produce graphs
        assert pc_result["graph"].shape == ges_result["graph"].shape
        
        # Both should have reasonable number of edges
        assert 0 <= pc_result["n_edges"] <= 9
        assert 0 <= ges_result["n_edges"] <= 9
