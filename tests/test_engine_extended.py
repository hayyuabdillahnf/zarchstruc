"""Additional closed-form and cross-method verification for R0.1.2."""
import sys, unittest, math, io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.design.portal_2d import PortalNode, PortalElement, solve_portal_2d
from engine.design.continuous_beam import ContinuousBeamInput, analyze_continuous_beam
from engine.design.deflection_check import check_deflection
from engine.design.steel_flexure import FlexureInput, design_flexure, find_lightest_beam_flexure
from engine.design.steel_profiles import get_profile
E,A,I,L,w=200e6,.01,1e-4,6,10
class Extended(unittest.TestCase):
    def test_pin_roller_exact_displacement(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,L,0,False,True)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
        self.assertAlmostEqual(r.max_disp_mm,5*w*L**4/(384*E*I)*1000,delta=.0051)
    def test_fixed_fixed(self):
        n=[PortalNode(0,0,0,True,True,True),PortalNode(1,L,0,True,True,True)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
        self.assertAlmostEqual(r.max_M_kNm,w*L**2/12,places=2)
        self.assertAlmostEqual(r.max_disp_mm,w*L**4/(384*E*I)*1000,delta=.0051)
        self.assertEqual(r.max_V_kN,30)
    def test_cantilever_udl(self):
        n=[PortalNode(0,0,0,True,True,True),PortalNode(1,L,0)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
        self.assertAlmostEqual(r.max_M_kNm,w*L**2/2,places=2)
        self.assertAlmostEqual(r.max_V_kN,w*L,places=2)
        self.assertAlmostEqual(r.max_disp_mm,w*L**4/(8*E*I)*1000,delta=.0051)
    def test_cantilever_point_load(self):
        n=[PortalNode(0,0,0,True,True,True),PortalNode(1,L,0)]
        r=solve_portal_2d(n,[PortalElement(0,0,1,E,A,I)],{1:(0,-20,0)})
        self.assertAlmostEqual(r.max_M_kNm,20*L,places=2)
        self.assertAlmostEqual(r.max_disp_mm,20*L**3/(3*E*I)*1000,delta=.0051)
    def test_reverse_connectivity(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,L,0,False,True)]
        a=solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
        b=solve_portal_2d(n,[PortalElement(0,1,0,E,A,I,w)])
        self.assertEqual((a.max_M_kNm,a.max_V_kN,a.max_disp_mm,a.reactions),
                         (b.max_M_kNm,b.max_V_kN,b.max_disp_mm,b.reactions))
    def test_portal_unstable(self):
        n=[PortalNode(0,0,0,False,True),PortalNode(1,L,0,False,True)]
        with self.assertRaises(ValueError):solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
    def test_portal_zero_length(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,0,0,False,True)]
        with self.assertRaises(ValueError):solve_portal_2d(n,[PortalElement(0,0,1,E,A,I,-w)])
    def test_portal_invalid_property(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(1,L,0,False,True)]
        with self.assertRaises(ValueError):solve_portal_2d(n,[PortalElement(0,0,1,E,-A,I,-w)])
    def test_portal_duplicate_node(self):
        n=[PortalNode(0,0,0,True,True),PortalNode(0,L,0,False,True)]
        with self.assertRaises(ValueError):solve_portal_2d(n,[PortalElement(0,0,0,E,A,I,-w)])
    def test_continuous_unequal_vs_stiffness(self):
        spans=[4,6,3,5]; xs=[0]
        for l in spans:xs.append(xs[-1]+l)
        nodes=[PortalNode(i,x,i*0,i==0,True) for i,x in enumerate(xs)]
        els=[PortalElement(i,i,i+1,E,A,I,-w) for i in range(len(spans))]
        a=analyze_continuous_beam(ContinuousBeamInput(spans,w))
        b=solve_portal_2d(nodes,els)
        for i in range(len(nodes)):
            expected=(a.V_right_kN[i-1] if i else 0)+(a.V_left_kN[i] if i<len(spans) else 0)
            self.assertAlmostEqual(b.reactions[i]['Ry_kN'],expected,delta=.02)
        self.assertAlmostEqual(b.max_M_kNm,max(abs(x) for x in a.M_support_kNm+a.M_max_span_kNm),delta=.02)
    def test_continuous_zero_udl(self):
        r=analyze_continuous_beam(ContinuousBeamInput([5,6],0))
        self.assertEqual(r.M_support_kNm,[0,0,0])
        self.assertEqual(r.V_left_kN,[0,0])
    def test_continuous_invalid(self):
        for spans,load in [([6,0],10),([6,6],-10),([6,float('nan')],10)]:
            with self.subTest(spans=spans,load=load), self.assertRaises(ValueError):
                analyze_continuous_beam(ContinuousBeamInput(spans,load))
    def test_deflection_magnitude_and_zero(self):
        self.assertEqual(check_deflection(6000,-25).status,'OK')
        self.assertEqual(check_deflection(6000,-25.01).status,'NG')
        self.assertEqual(check_deflection(6000,0).usage_percent,0)
        self.assertTrue(math.isinf(check_deflection(6000,0).ratio))
    def test_deflection_invalid(self):
        with self.assertRaises(ValueError):check_deflection(0,1)
        with self.assertRaises(ValueError):check_deflection(6000,float('nan'))
        with self.assertRaises(ValueError):check_deflection(6000,1,0)
    def test_steel_span_vs_bracing(self):
        name='WF400x200x8x13'; span=6000; Mu=45; service=7.2
        a=design_flexure(FlexureInput(name,'BJ41',Mu,2000,span_mm=span,w_service_kN_per_m=service))
        b=design_flexure(FlexureInput(name,'BJ41',Mu,4000,span_mm=span,w_service_kN_per_m=service))
        expected=5*service*span**4/(384*200000*get_profile(name).Ix_mm4)
        self.assertAlmostEqual(a.delta_mm,expected,places=9)
        self.assertEqual(a.delta_mm,b.delta_mm)
        self.assertEqual(a.Vu_kN,b.Vu_kN)
        self.assertAlmostEqual(a.Vu_kN,30)
        self.assertEqual(a.delta_limit_mm,25)
    def test_steel_legacy(self):
        r=design_flexure(FlexureInput('WF400x200x8x13','BJ41',45,6000))
        self.assertEqual(r.Vu_kN,30)
        self.assertIn('Asumsi lama',r.explanation)
    def test_steel_invalid_bracing(self):
        with self.assertRaises(ValueError):
            design_flexure(FlexureInput('WF400x200x8x13','BJ41',45,7000,span_mm=6000))
    def test_steel_auto_service(self):
        name,r=find_lightest_beam_flexure(45,'BJ41',2000,span_mm=6000,w_service_kN_per_m=7.2)
        self.assertIsNotNone(name)
        self.assertEqual(r.w_service_kN_per_m,7.2)
        self.assertEqual(r.Vu_kN,30)
if __name__=='__main__':unittest.main(verbosity=2)
