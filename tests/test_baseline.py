"""Independent verification of recovered v2 source; failed checks intentionally retained."""
import sys, unittest, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.design.portal_2d import PortalNode, PortalElement, solve_portal_2d, build_simple_portal
from engine.design.continuous_beam import ContinuousBeamInput, analyze_continuous_beam
from engine.design.steel_profiles import get_material
class BaselineChecks(unittest.TestCase):
    def test_steel_E(self):
        self.assertEqual(get_material('BJ37')['E'],200000)
    def test_beam_udl_reactions(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,6,0,False,True)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,200e6,.01,1e-4,-10)])
        self.assertAlmostEqual(r.reactions[0]['Ry_kN'],30,places=2)
        self.assertAlmostEqual(r.reactions[1]['Ry_kN'],30,places=2)
    def test_beam_udl_peak_moment(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,6,0,False,True)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,200e6,.01,1e-4,-10)])
        self.assertAlmostEqual(r.max_M_kNm,45,places=2)
    def test_gravity_direction(self):
        n,e=build_simple_portal(1,1,6,3.5,'WF400x200x8x13','H250x250x9x14','BJ41',15)
        r=solve_portal_2d(n,e)
        self.assertAlmostEqual(sum(x['Ry_kN'] for x in r.reactions.values()),90,places=2)
    def test_three_span_support_moment(self):
        # Equal spans, uniform EI and UDL: symmetric three-moment equations.
        r=analyze_continuous_beam(ContinuousBeamInput([6,6,6],10))
        self.assertAlmostEqual(r.M_support_kNm[1],-36,places=2)
    def test_two_span_positive_reaction(self):
        # End support reaction = 3wL/8 for two equal spans, UDL.
        r=analyze_continuous_beam(ContinuousBeamInput([6,6],10))
        self.assertAlmostEqual(r.V_left_kN[0],22.5,places=2)
    def test_negative_deflection_magnitude(self):
        from engine.design.deflection_check import check_deflection
        self.assertEqual(check_deflection(6000,-100).status,'NG')
if __name__=='__main__':unittest.main(verbosity=2)
