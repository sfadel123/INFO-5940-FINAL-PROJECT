from hypothesis import given, strategies as st
from travel_planner.application.inference_budget import cost, Usage


@given(st.integers(0,16000), st.integers(0,1200), st.integers(0,16000))
def test_bounds(inputs, outputs, discount):
    cached = min(discount, inputs)
    assert 0 <= cost(Usage(inputs,cached,outputs)) == cost(Usage(inputs,0,outputs))-675*cached <= 17_400_000
