"""Independent OpenSees comparisons, with explicit global gravity loads."""
import math
import pytest
from engine.loads.gravity import FloorStrip, MemberGravity, analyze_gravity
from engine.design.portal_2d import PortalNode, PortalElement

@pytest.mark.parametrize('model',['vertical','inclined','asymmetric_frame'])
def test_external_gravity(model):
    ops=pytest.importorskip('openseespy.opensees')
    E,A,I=25e6,.15,.003
    if model=='asymmetric_frame':
        nodes=[PortalNode(1,0,0,True,True,True),PortalNode(2,5,0,True,True,True),
               PortalNode(3,0,3),PortalNode(4,5,3)]
        # Asymmetric stiffness; reverse right column orientation.
        elements=[PortalElement(1,1,3,E,A,I),PortalElement(2,4,2,E,.2,.005),
                  PortalElement(3,3,4,E,A,I)]
        loads=[MemberGravity(1,24),MemberGravity(2,24),
               MemberGravity(3,24,floor=FloorStrip(3,.1,24,1,2))]
        # Explicit D and L, checked without relying on load assembler output.
        qs=[(3.6,0),(4.8,0),(13.8,6)]
    else:
        nodes=[PortalNode(1,0,0,True,True,True),PortalNode(2,0 if model=='vertical' else 3,4)]
        elements=[PortalElement(1,1,2,E,A,I)]
        loads=[MemberGravity(1,24)]
        qs=[(3.6,0)]
    res=analyze_gravity(nodes,elements,loads)
    for name,fd,fl in [('D',1,0),('1.4D',1.4,0),('1.2D+1.6L',1.2,1.6)]:
        ops.wipe()
        try:
            ops.model('basic','-ndm',2,'-ndf',3)
            for n in nodes:
                ops.node(n.id,n.x,n.y)
                if n.fix_x or n.fix_y or n.fix_r:
                    ops.fix(n.id,int(n.fix_x),int(n.fix_y),int(n.fix_r))
            ops.geomTransf('Linear',1)
            for e in elements:
                ops.element('elasticBeamColumn',e.id,e.n1,e.n2,e.A_m2,e.E_kPa,e.I_m4,1)
            ops.timeSeries('Linear',1);ops.pattern('Plain',1,1)
            for e,(D,L) in zip(elements,qs):
                a,b=nodes[e.n1-1],nodes[e.n2-1]
                length=math.hypot(b.x-a.x,b.y-a.y)
                q=fd*D+fl*L
                ops.eleLoad('-ele',e.id,'-type','-beamUniform',-q*(b.x-a.x)/length,-q*(b.y-a.y)/length)
            ops.constraints('Plain');ops.numberer('Plain');ops.system('BandGeneral')
            ops.integrator('LoadControl',1.);ops.algorithm('Linear');ops.analysis('Static')
            assert ops.analyze(1)==0
            ops.reactions()
            r=res.combinations[name]['result']
            for n in nodes:
                assert list(r.node_displacements[n.id].values())==pytest.approx(ops.nodeDisp(n.id),rel=1e-6,abs=1e-9)
                if n.fix_x or n.fix_y or n.fix_r:
                    assert list(r.reactions_raw[n.id].values())==pytest.approx(ops.nodeReaction(n.id),rel=1e-6,abs=1e-7)
            for e in elements:
                assert r.member_results[e.id]['end_forces_local']==pytest.approx(ops.eleResponse(e.id,'localForce'),rel=1e-6,abs=1e-7)
        finally:
            ops.wipe()
