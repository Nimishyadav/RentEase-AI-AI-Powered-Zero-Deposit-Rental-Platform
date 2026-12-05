import pytest
from backend.services.calculator import calculate_rental

def test_example_calculation():
    result=calculate_rental(12000,1000,6,0.5)
    assert result["monthly_total_payment"]==13000
    assert result["total_rent"]==72000
    assert result["total_contributions"]==6000
    assert result["estimated_refund"]==3000
    assert result["retained_contribution"]==3000
    assert result["total_financial_outflow"]==75000
    assert result["illustrative_only"] is True

@pytest.mark.parametrize("args",[(0,1000,6,.5),(1000,-1,6,.5),(1000,1000,0,.5),(1000,1000,6,1.1)])
def test_invalid_calculator_inputs(args):
    with pytest.raises(ValueError): calculate_rental(*args)
