"""External solver test; missing dependency is a real SKIP, never PASS."""
import pytest
from engine.design.portal_2d import PortalNode, PortalElement, solve_portal_2d

def test_opensees_meshed_simple_beam():
    ops=pytest.importorskip("openseespy.opensees")
    ops.wipe()
    E,A,I,L,w=23_500_000.,.15,.003125,6.,-10.
    try:
        ops.model("basic","-ndm",2,"-ndf",3)
        # Independent discretization: midpoint is explicit in OpenSees.
        ops.node(1,0.,0.); ops.node(2,L/2,0.); ops.node(3,L,0.)
        ops.fix(1,1,1,0); ops.fix(3,0,1,0)
        ops.geomTransf("Linear",1)
        ops.element("elasticBeamColumn",1,1,2,A,E,I,1)
        ops.element("elasticBeamColumn",2,2,3,A,E,I,1)
        ops.timeSeries("Linear",1); ops.pattern("Plain",1,1)
        for tag in (1,2): ops.eleLoad("-ele",tag,"-type","-beamUniform",w)
        ops.constraints("Plain");ops.numberer("Plain");ops.system("BandGeneral")
        ops.integrator("LoadControl",1.);ops.algorithm("Linear");ops.analysis("Static")
        assert ops.analyze(1)==0
        ops.reactions()
        r=solve_portal_2d([PortalNode(0,0,0,True,True),PortalNode(1,L,0,False,True)],
                           [PortalElement(0,0,1,E,A,I,w)])
        assert r.max_disp_mm==pytest.approx(abs(ops.nodeDisp(2,2))*1000,abs=.011)
        assert r.max_M_kNm==pytest.approx(abs(ops.eleResponse(1,"localForce")[5]),abs=.011)
        assert r.max_V_kN==pytest.approx(abs(ops.eleResponse(1,"localForce")[1]),abs=.011)
        assert r.reactions[0]["Ry_kN"]==pytest.approx(ops.nodeReaction(1,2),abs=.011)
        assert r.reactions[1]["Ry_kN"]==pytest.approx(ops.nodeReaction(3,2),abs=.011)
    finally:
        ops.wipe()
