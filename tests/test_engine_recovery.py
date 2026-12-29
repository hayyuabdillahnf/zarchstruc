"""Analytical engineering regressions, independent of the archived DeepSeek samples."""
import math
import numpy as np
import pytest
from engine.design.portal_2d import PortalNode as N, PortalElement as E, solve_portal_2d, build_simple_portal
from engine.design.continuous_beam import ContinuousBeamInput, analyze_continuous_beam
from engine.design.deflection_check import check_deflection
from engine.design.beam_flexure import FlexureInput as F, design_beam_flexure
from engine.design.beam_shear import ShearInput as S, design_beam_shear
from engine.design.steel_flexure import FlexureInput as Steel, design_flexure
from engine.design.steel_profiles import WF_PROFILES, get_profile, get_material

EC=23_500_000.0  # 23500 MPa, kN/m²
A=.15
I=.3*.5**3/12
L=6.
W=10.
def member(n1=0,n2=1,w=-W):
    return E(0,n1,n2,EC,A,I,w)
def near(a,b):
    assert a == pytest.approx(b, abs=.011)
def simple():
    return [N(0,0,0,True,True),N(1,L,0,False,True)]

def test_simple_beam_interior():
    r=solve_portal_2d(simple(),[member()])
    near(r.max_M_kNm,W*L**2/8)
    near(r.max_V_kN,W*L/2)
    near(r.max_disp_mm,5*W*L**4/(384*EC*I)*1000)
    near(r.reactions[0]['Ry_kN'],30)
    near(r.reactions[1]['Ry_kN'],30)

def test_fixed_beam_all_dof():
    r=solve_portal_2d([N(0,0,0,True,True,True),N(1,L,0,True,True,True)],[member()])
    near(r.max_M_kNm,W*L**2/12)
    near(r.max_disp_mm,W*L**4/(384*EC*I)*1000)

def test_cantilever_udl():
    r=solve_portal_2d([N(0,0,0,True,True,True),N(1,L,0)],[member()])
    near(r.max_M_kNm,W*L**2/2)
    near(r.max_disp_mm,W*L**4/(8*EC*I)*1000)

def test_cantilever_tip_load():
    r=solve_portal_2d([N(0,0,0,True,True,True),N(1,L,0)],[member(w=0)],{1:(0,-15,0)})
    near(r.max_M_kNm,15*L)
    near(r.max_disp_mm,15*L**3/(3*EC*I)*1000)

def test_inclined_axial():
    n=[N(0,0,0,True,True,True),N(1,3,4)]
    r=solve_portal_2d(n,[member(w=0)],{1:(60,80,0)})
    near(r.max_N_kN,100)
    near(r.max_M_kNm,0)
    near(r.max_disp_mm,100*5/(EC*A)*1000)
    near(r.reactions[0]['Rx_kN'],-60)
    near(r.reactions[0]['Ry_kN'],-80)

def test_reversed_connectivity():
    a=solve_portal_2d(simple(),[member()])
    b=solve_portal_2d(simple(),[member(1,0,W)])
    near(a.max_M_kNm,b.max_M_kNm)
    near(a.max_disp_mm,b.max_disp_mm)
    assert a.reactions==b.reactions

def test_portal_gravity_sign():
    p=next(iter(WF_PROFILES))
    n,e=build_simple_portal(1,1,6.,3.5,p,p,'BJ37',15.)
    r=solve_portal_2d(n,e)
    near(sum(v['Ry_kN'] for v in r.reactions.values()),90)
    near(sum(v['Rx_kN'] for v in r.reactions.values()),0)

@pytest.mark.parametrize('nodes,elems,loads',[
    ([],[],None),
    ([N(0,0,0),N(1,6,0)],[member()],None),
    (simple(),[member(),member()],None),
    ([N(0,0,0),N(0,1,0)],[member()],None),
    (simple(),[E(0,0,1,-EC,A,I,-W)],None),
    (simple(),[E(0,0,1,EC,A,0,-W)],None),
    (simple(),[member()],{9:(1,2,3)}),
    (simple(),[member()],{1:(0,float('nan'),0)}),
])
def test_invalid_model(nodes,elems,loads):
    with pytest.raises(ValueError):
        solve_portal_2d(nodes,elems,loads)

def test_continuous_three_spans():
    r=analyze_continuous_beam(ContinuousBeamInput([6,6,6],10))
    assert r.M_support_kNm==[0,-36,-36,0]
    near(sum(r.V_left_kN+r.V_right_kN),180)

def test_continuous_two_spans():
    r=analyze_continuous_beam(ContinuousBeamInput([6,6],10))
    near(r.V_left_kN[0],22.5)
    near(r.M_support_kNm[1],-45)

def test_continuous_four_unequal_cross_method():
    spans=[3.,4.,5.,6.]
    r=analyze_continuous_beam(ContinuousBeamInput(spans,10))
    nodes=[N(i,x,0,i==0,True) for i,x in enumerate([0,*np.cumsum(spans)])]
    e=[E(i,i,i+1,EC,A,I,-10) for i in range(4)]
    dsm=solve_portal_2d(nodes,e)
    near(dsm.max_M_kNm,max(abs(x) for x in r.M_support_kNm+r.M_max_span_kNm))
    for i in range(5):
        rv=(r.V_right_kN[i-1] if i else 0)+(r.V_left_kN[i] if i<4 else 0)
        assert dsm.reactions[i]['Ry_kN']==pytest.approx(rv,abs=.025)

def test_continuous_zero_load():
    r=analyze_continuous_beam(ContinuousBeamInput([4,5],0))
    assert all(x==0 for x in r.M_support_kNm+r.V_left_kN+r.M_max_span_kNm)

def test_signed_displacement():
    assert check_deflection(6000,-100).status=='NG'
    assert check_deflection(6000,-10).status=='OK'
    with pytest.raises(ValueError): check_deflection(0,10)

def test_rc_flexure_capacity_geometry():
    r=design_beam_flexure(F(300,500,25,400,150))
    assert r.status=='OK' and r.spacing_ok and r.width_check_ok
    assert r.As_min_mm2<=r.As_provided_mm2<=r.As_max_mm2
    assert r.eps_t>=.005 and r.phiMn_kNm>=150
    a=r.As_provided_mm2*400/(.85*25*300)
    assert r.phiMn_kNm==pytest.approx(.9*r.As_provided_mm2*400*(r.d_mm-a/2)/1e6)

def test_rc_narrow_or_overload_rejected():
    r=design_beam_flexure(F(150,250,25,400,1800))
    assert r.status=='NG' and not r.bars

def test_rc_invalid_geometry():
    with pytest.raises(ValueError): design_beam_flexure(F(0,500,25,400,10))
    assert design_beam_flexure(F(200,80,25,400,10)).status=='NG'

def test_shear_minimum_and_capacity():
    r=design_beam_shear(S(300,500,25,400,150,439,10,2))
    assert r.status=='OK'
    assert r.s_used_mm<=r.s_max_mm and r.s_used_mm>=50
    assert r.Av_s_required_mm2_per_mm>=max(.062*math.sqrt(25),.35)*300/400
    assert r.phiVn_kN>=150
    assert r.phiVn_kN<=.75*(r.Vc_kN+.66*math.sqrt(25)*300*439/1000)+1e-8

def test_shear_impossible_spacing():
    r=design_beam_shear(S(300,100,25,400,5,80,10,2))
    assert r.status=='NG' and r.s_used_mm==0

def test_shear_overload():
    assert design_beam_shear(S(300,500,25,400,2000,439)).status=='NG'

def test_steel_span_vs_bracing_and_load():
    p=next(iter(WF_PROFILES))
    r=design_flexure(Steel(p,'BJ37',45,2000,span_mm=6000,service_udl_kN_per_m=7.2))
    assert r.Vu_kN==30 and r.w_service_kN_per_m==7.2
    near(r.delta_mm,5*7.2*6000**4/(384*get_material('BJ37')['E']*get_profile(p).Ix_mm4))
    assert r.delta_limit_mm==25
    with pytest.raises(ValueError):
        design_flexure(Steel(p,'BJ37',45,7000,span_mm=6000))
