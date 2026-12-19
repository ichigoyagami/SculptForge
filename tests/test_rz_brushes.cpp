// SPDX-License-Identifier: GPL-3.0-or-later
#include "TestHarness.h"
#include "core/Primitives.h"
#include "core/Sculpt.h"
#include "core/BrushAlpha.h"
#include "core/Commands.h"
#include <cmath>
using namespace sf;
namespace {
constexpr Symmetry none{false,false,false};
float stroke(bool rz,BrushType type,float intensity,int count=1) {
    auto d=makeDoc(makePlane(48));d.sculptor.beginStroke(d.mesh,"test");
    DabParams p;p.rzBehavior=rz;p.center={0,0,0};p.viewDir={0,-1,0};p.radius=.4f;p.strength=intensity;p.strokeDelta={.02f,0,0};
    for(int i=0;i<count;++i)d.sculptor.dab(d.mesh,d.bvh,type,p,none);
    d.sculptor.endStroke();float hi=0;for(auto q:d.mesh.positions)hi=std::max(hi,q.y);return hi;
}
}
TEST(rz_brush_variants_preserve_native_and_intensity_response) {
    for(auto t:{BrushType::Clay,BrushType::ClayBlock}) {
        const auto low=stroke(true,t,.1f),mid=stroke(true,t,.5f),high=stroke(true,t,1);
        CHECK(low>0);CHECK(low<mid*.5f);CHECK(mid<high);
        CHECK(std::abs(stroke(false,t,.5f)-mid)>1e-4f);
    }
    CHECK(stroke(true,BrushType::Clay,.5f,12)<.03f); // stroke-stable clay plane
}
TEST(rz_smooth_removes_lumps_and_respects_mask_and_stencil) {
    auto mesh=makePlane(64);for(auto& p:mesh.positions)p.y=.1f*std::exp(-(p.x*p.x+p.z*p.z)*150);
    mesh.recomputeAllNormals();
    auto run=[&](bool rz,bool mask,bool stencil){auto d=makeDoc(mesh);if(mask)d.mesh.ensureMask(1);
        Stencil image; Image black;black.width=2;black.height=2;black.rgba.assign(16,0);image.set(std::move(black),"Black","");
        DabParams p;p.rzBehavior=rz;p.center={0,0,0};p.viewDir={0,-1,0};p.radius=.5f;p.strength=.8f;
        if(stencil)p.stencil.stencil=&image;
        d.sculptor.beginStroke(d.mesh,"Smooth");d.sculptor.dab(d.mesh,d.bvh,BrushType::Smooth,p,none);d.sculptor.endStroke();
        float high=0;for(auto q:d.mesh.positions)high=std::max(high,q.y);return high;};
    CHECK(run(true,false,false)<run(false,false,false));
    CHECK(std::abs(run(true,true,false)-.1f)<1e-6f);
    CHECK(std::abs(run(true,false,true)-.1f)<1e-6f);
}
TEST(rz_dynamesh_preserves_surface_net_quad_topology) {
    auto d=makeDoc(makeQuadSphere(6));CommandRegistry r;
    CHECK(r.execute(d,"dynamesh",{{"resolution",32.0}}).ok);
    CHECK(d.mesh.quadCount()>0);CHECK(2*d.mesh.quadCount()==d.mesh.triangleCount());
    CHECK(d.undo.undoCount()==1);
}
