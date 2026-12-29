"""Analytical independent fixtures (not snapshots of solver output)."""
import math
import pytest
from engine.loads.gravity import FloorStrip, WallStrip, MemberGravity, gravity_line_load, analyze_gravity, one_way_width
from engine.design.portal_2d import PortalNode, PortalElement
from engine.design.rc_validation import RCLayout, check_rc_layout, design_gravity_beam
from dataclasses import replace

def fixture():
    return MemberGravity(1,24,.114,FloorStrip(3,.12,24,1,2),WallStrip(3,.1,10))

def test_load_ledger():
    q=gravity_line_load(.15,fixture())
    assert one_way_width(2,4)==3
    assert q['member_self_kN_m']==pytest.approx(2.736)
    assert q['slab_kN_m']==pytest.approx(8.64)
    assert q['superimposed_kN_m']==3
    assert q['wall_kN_m']==pytest.approx(3)
    assert q['D_kN_m']==pytest.approx(17.376)
    assert q['L_kN_m']==6

def test_gravity_simple_beam_design():
    r=design_gravity_beam(6,300,500,25,400,420,40,fixture())
    assert r['governing']=='1.2D+1.6L'
    assert r['combinations']['1.2D+1.6L']['w_kN_m']==pytest.approx(30.4512)
    assert r['combinations']['1.2D+1.6L']['M_kNm']==pytest.approx(137.0304)
    assert r['combinations']['1.2D+1.6L']['V_kN']==pytest.approx(91.3536)
    assert r['status']=='PASS_LIMITED'
    assert all(r['check']['checks'].values())

def test_dead_only_governs():
    r=design_gravity_beam(6,300,500,25,400,420,40,MemberGravity(1,24))
    assert r['governing']=='1.4D'
    assert r['combinations']['1.4D']['w_kN_m']==pytest.approx(5.04)

@pytest.mark.parametrize('end',[(0,4),(3,4),(-3,4)])
def test_cantilever_gravity(end):
    E,A,I=25e6,.15,.003
    n=[PortalNode(1,0,0,True,True,True),PortalNode(2,*end)]
    e=[PortalElement(1,1,2,E,A,I)]
    res=analyze_gravity(n,e,[MemberGravity(1,24)])
    r=res.combinations['D']['result']
    L=math.hypot(*end); q=3.6
    assert r.reactions_raw[1]['Ry_kN']==pytest.approx(q*L)
    assert r.reactions_raw[1]['Mz_kNm']==pytest.approx(q*L*end[0]/2)
    assert r.member_results[1]['N_min_kN']==pytest.approx(-q*end[1])
    assert r.member_results[1]['N_max_kN']==pytest.approx(0,abs=1e-8)
    # Tip axial and transverse deflections from continuum equations.
    u=-q*end[1]/L*L**2/(2*E*A)
    v=-q*end[0]/L*L**4/(8*E*I)
    d=r.node_displacements[2]
    assert d['ux_m']==pytest.approx(u*end[0]/L-v*end[1]/L,abs=1e-9)
    assert d['uy_m']==pytest.approx(u*end[1]/L+v*end[0]/L,abs=1e-9)
    assert res.strength_envelope[1]['N_min_kN']==pytest.approx(-1.4*q*end[1])

def test_simple_span_member_envelope():
    n=[PortalNode(1,0,0,True,True),PortalNode(2,6,0,False,True)]
    e=[PortalElement(1,1,2,25e6,.15,.003)]
    r=analyze_gravity(n,e,[fixture()])
    m=r.strength_envelope[1]
    assert m['M_max_kNm']==pytest.approx(137.0304)
    assert m['M_max_kNm_combo']=='1.2D+1.6L'
    assert m['V_max_kN']==pytest.approx(91.3536)
    assert m['V_min_kN']==pytest.approx(-91.3536)
    for result in r.combinations.values():
        assert result['imbalance_kN']==pytest.approx(0,abs=1e-7)
        assert result['moment_imbalance_kNm']==pytest.approx(0,abs=1e-7)

def test_explicit_rc_layout_hand_calculation():
    x=RCLayout(300,500,25,400,420,40,3,22,10,150)
    r=check_rc_layout(x,130,90)
    assert r['status']=='PASS_LIMITED'
    assert r['d_mm']==439
    assert r['As_mm2']==pytest.approx(1140.398133)
    assert r['phiMn_kNm']==pytest.approx(165.5404,abs=.04)
    assert r['Vc_kN']==pytest.approx(111.945)
    assert r['Vs_kN']==pytest.approx(193.081,abs=.04)
    assert r['phiVn_kN']==pytest.approx(228.77,abs=.04)

@pytest.mark.parametrize('update,failed',[
    ({'s_mm':350},'stirrup_spacing'),
    ({'b_mm':150},'clear_spacing'),
    ({'n_bars':2,'db_mm':10},'minimum_As'),
    ({'n_bars':8,'db_mm':32},'tension_controlled')])
def test_reject_rc_layout(update,failed):
    x=RCLayout(300,500,25,400,420,40,3,22,10,150)
    r=check_rc_layout(replace(x,**update),130,90)
    assert r['status']=='NG' and not r['checks'][failed]

def test_overload_rc():
    r=check_rc_layout(RCLayout(300,500,25,400,420,40,3,22,10,150),1000,1000)
    assert r['status']=='NG' and not r['checks']['flexural_strength'] and not r['checks']['shear_strength']

@pytest.mark.parametrize('loads',[[],[MemberGravity(1,24),MemberGravity(1,24)],[MemberGravity(1,24,floor=FloorStrip(3,.1,24,1,2))],[MemberGravity(1,24,.2)]])
def test_invalid_member_loads(loads):
    with pytest.raises(ValueError):
        analyze_gravity([PortalNode(1,0,0,True,True,True),PortalNode(2,0,4)],[PortalElement(1,1,2,25e6,.15,.003)],loads)

def test_double_count_rejected():
    with pytest.raises(ValueError):
        analyze_gravity([PortalNode(1,0,0,True,True,True),PortalNode(2,0,4)],
                        [PortalElement(1,1,2,25e6,.15,.003,-1)],[MemberGravity(1,24)])
