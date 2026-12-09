import numpy as np

from classical import sine_table as st


def test_table_close_to_true_sine():
    ang = np.arange(1, 25) * st.STEP
    assert np.abs(st.TABLE - st.R * np.sin(np.radians(ang))).max() < 1.5


def test_quadrant_symmetry():
    for t in [10.0, 47.3, 80.0]:
        assert np.isclose(st.rsin(180 - t), st.rsin(t))
        assert np.isclose(st.rsin(180 + t), -st.rsin(t))
        assert np.isclose(st.rsin(360 - t), -st.rsin(t))


def test_arc_rsin_inverts_rsin():
    t = np.linspace(-89, 89, 200)
    assert np.allclose(st.arc_rsin(st.rsin(t)), t, atol=1e-9)
