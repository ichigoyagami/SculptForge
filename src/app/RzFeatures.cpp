// SPDX-License-Identifier: GPL-3.0-or-later
// RZ additions are opt-in. Native lighting, history, deformers and brush kernels stay upstream.
#include "app/App.h"
#include "app/RzBrushNames.h"
#include "app/Ui.h"
#include "app/Palettes.h"
#include "core/Primitives.h"
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace sf {
void App::pollRzReference() {
    std::string path;
    { std::lock_guard lock(alphaMutex_); path.swap(rzReferencePending_); }
    if (!path.empty()) loadSpotlight(path);
}

void App::registerRzActions() {
    const BrushType variants[] = {BrushType::Clay, BrushType::ClayBlock, BrushType::Smooth, BrushType::SharpCrease};
    const char* ids[] = {"rz.clay", "rz.clay_buildup", "rz.smooth", "rz.dam_standard"};
    const char* labels[] = {"RZClay", "RZClayBuildUp", "RZSmooth", "RZDamStandard"};
    for (int i = 0; i < 4; ++i) {
        Action a;
        a.id = ids[i]; a.label = labels[i]; a.palette = "Brush";
        a.description = "Use the retained RZ brush behaviour. Available beside the upstream brushes in the brush picker, library and shelves.";
        a.run = [this, type = variants[i]] {
            endStroke();
            if (polyMode_) setPolyMode(false);
            if (gizmoActive()) setGizmoMode(GizmoMode::Off);
            setStrokeLatch(StrokeLatch::None);
            brush_ = type; doc_.activeBrush = -1; rzBrush_ = true; rzProfile_.clear();
            paintMode_ = false; guidesMode_ = false; edgesMode_ = false; maskBrush_.on = false;
            leaveDrawModesStatus(); syncBrushSettings();
            status_ = std::string("Brush: ") + rzBrushName(type);
        };
        a.checked = [this, type = variants[i]] { return rzBrush_ && brush_ == type && doc_.activeBrush < 0 && !paintMode_ && !guidesMode_; };
        actions_.add(std::move(a));
    }
    Action a;
    a.id = "rz.new_quad_sphere"; a.label = "New Quad Sphere"; a.palette = "RZ Features";
    a.description = "Start a sculpt from an all-quad sphere. The native sphere remains available separately.";
    a.run = [this] { confirmDiscard([this] { runCommand("rz_new_sphere"); }); };
    actions_.add(std::move(a));
    commands_.add({"rz_new_sphere", "Replace the document with an all-quad sphere.",
        {{"resolution", ParamSpec::Type::Number, "Cells per cube edge, 8-256; default 64"}},
        [this](Document& doc, const Args& args) {
            const double value=argNumber(args,"resolution",64);
            if (!std::isfinite(value)) return CommandResult{false,"Invalid quad sphere resolution"};
            doc.setMesh(makeQuadSphere(int(std::clamp(value,8.0,256.0))),"Quad Sphere"); doc.path.clear();
            frameView(sceneBounds());
            return CommandResult{true,"Quad sphere: "+std::to_string(doc.mesh.quadCount())+" quads"};
        }});
    a = {};
    a.id = "rz.replay"; a.label = "Repeat Last Stroke / Action"; a.palette = "RZ Features";
    a.shortcut = "1";
    a.description = "Repeat the recorded stroke, including brush, modifiers, pressure and symmetry; restore the selected brush afterward.";
    a.run = [this] { replayLastStroke(); };
    actions_.add(std::move(a));
    a = {}; a.id = "rz.view_cube"; a.label = "View Cube"; a.palette = "RZ Features";
    a.run = [this] { showViewCube_ = !showViewCube_; doc_.modified = true; };
    a.checked = [this] { return showViewCube_; }; actions_.add(std::move(a));
    a = {}; a.id = "rz.dynamesh"; a.label = "DynaMesh (Quads)"; a.palette = "RZ Features";
    a.description = "Rebuild as surface-net quads using the native background voxel remesher. Keep Masked may leave transition triangles.";
    a.run = [this] { startVoxelRemesh(); }; a.enabled = [this] { return !voxelRemesh_ && doc_.mesh.triangleCount() > 0; };
    actions_.add(std::move(a));
    commands_.add({"rz_brush_settings", "Settings for the retained RZ brush variants; upstream brushes are unaffected.",
        {{"enabled", ParamSpec::Type::Bool, "Use modified behaviour"},
         {"follow", ParamSpec::Type::Bool, "Clay follows stroke direction"},
         {"passes", ParamSpec::Type::Number, "Smooth passes (0 adaptive, 1-64 explicit)"},
         {"mode", ParamSpec::Type::Number, "Smooth: 0 standard, 1 stronger, 2 volume"},
         {"clay_depth", ParamSpec::Type::Number, "Clay depth, 0-2"},
         {"pinch", ParamSpec::Type::Number, "Dam Standard transverse pinch, 0-1"}},
        [this](Document&, const Args& args) {
            rzBrush_ = argBool(args,"enabled",rzBrush_); clayFollowStroke_ = argBool(args,"follow",clayFollowStroke_);
            auto num = [&](const char* key, float old, float lo, float hi) {
                const double v = argNumber(args,key,old); return std::isfinite(v) ? std::clamp(float(v),lo,hi) : old;
            };
            smoothPasses_ = int(num("passes",float(smoothPasses_),0,64)); rzSmoothMode_ = int(num("mode",float(rzSmoothMode_),0,2));
            clayDepth_ = num("clay_depth",clayDepth_,0,2); damPinch_ = num("pinch",damPinch_,0,1);
            doc_.modified = true; return CommandResult{true,"RZ brush settings updated"};
        }});
}

void App::drawPalette_Rz() {
    ImGui::PushItemWidth(-1.0f);
    ImGui::TextWrapped("0.14.4 + RZ. Native tools and RZ additions share one document and one history.");
    if (ImGui::CollapsingHeader("Modified Brushes", ImGuiTreeNodeFlags_DefaultOpen)) {
        if (rzBrush_ && doc_.activeBrush < 0) ImGui::Text("Active: %s", rzBrushName(brush_));
        else ImGui::Text("Active: Upstream %s", brushLabel(brush_));
        const char* ids[] = {"rz.clay","rz.clay_buildup","rz.smooth","rz.dam_standard"};
        for (const char* id : ids) ui::ActionButton(*this,id, ImVec2(-1,0));
        if (ImGui::Button("Use Upstream Behaviour", ImVec2(-1,0))) { endStroke(); rzBrush_ = false; syncBrushSettings(); }
        ImGui::Checkbox("Clay follows stroke", &clayFollowStroke_);
        ui::SliderInside("##rz_clayDepth_", &clayDepth_,0,2,"Clay depth %.2f");
        ui::SliderInside("##rz_damPinch_", &damPinch_,0,1,"Dam pinch %.2f");
        ImGui::TextUnformatted("Smooth mode");
        ImGui::Combo("##rz_smooth_mode", &rzSmoothMode_,"Standard\0Stronger\0Volume\0");
        tray::SliderInt("##rz_smooth_passes", &smoothPasses_,0,64,"Smooth passes %d");
        ImGui::TextWrapped("Passes 0 adapts to mesh density. Hold Shift to use RZ Smooth while an RZ brush is active. Micro levels use the upstream micro kernels.");
        ui::SliderInside("##rz_strength_", &strength_,0,1,"Intensity %.2f");
        ui::SliderInside("##rz_smoothStrength_", &smoothStrength_,0,1,"Smooth intensity %.2f");
        ui::SliderInside("##rz_focalShift_", &focalShift_,-1,1,"Focal Shift / Falloff %.2f");
        ImGui::Checkbox("Backface Mask", &frontFacesOnly_);
        ui::ActionButton(*this,"rz.replay",ImVec2(-1,0));
    }
    if (ImGui::CollapsingHeader("Reference Image", ImGuiTreeNodeFlags_DefaultOpen)) {
        ImGui::TextWrapped("New multi-image references: View > Reference images. Legacy RZ image below.");
        ui::ActionButton(*this,"rz.reference.panel",ImVec2(-1,0));
        ui::ActionButton(*this,"rz.reference.add",ImVec2(-1,0));
        ui::ActionButton(*this,"rz.view_cube",ImVec2(-1,0));
        ui::SliderInside("##rz_renderSettings__meshOpacity", &renderSettings_.meshOpacity,0,1,"Mesh opacity %.2f");
    }
    if (ImGui::CollapsingHeader("Spotlight / Stencil")) {
        ImGui::TextWrapped("Upstream image projection: sculpt through brightness or paint its colours. Independent of the reference image.");
        drawStencilSection();
    }
    if (ImGui::CollapsingHeader("DynaMesh")) {
        ui::ActionButton(*this,"rz.new_quad_sphere",ImVec2(-1,0));
        tray::SliderInt("##rz_resolution", &voxelResolution_,32,4096,"Resolution %d");
        ImGui::Checkbox("Keep masked", &voxelKeepMasked_);
        ui::ActionButton(*this,"rz.dynamesh",ImVec2(-1,0));
        ImGui::TextWrapped("Surface-net quads. Preserved masked regions can introduce transition triangles. Native Quick Remesh and Quad Remesh remain in Mesh.");
    }
    if (ImGui::CollapsingHeader("Knife / Clip / Slice")) {
        ImGui::TextWrapped("RZ profile tools use Ctrl+Shift gestures. Slice keeps both sides as face groups. Native Cut remains available separately.");
        const char* operations[] = {"knife","clip","slice"};
        for (const char* op : operations) {
            ImGui::PushID(op);
            ImGui::TextUnformatted(op);
            if (ImGui::Button("Line")) { rzProfile_ = op; hideShape_ = SelectShape::CutLine; }
            ImGui::SameLine();
            if (ImGui::Button("Polyline")) { rzProfile_ = op; hideShape_ = SelectShape::CutPolyline; }
            if (std::string_view(op) != "knife") {
                ImGui::SameLine(); if (ImGui::Button("Rectangle")) { rzProfile_ = op; hideShape_ = SelectShape::CutRect; }
            }
            ImGui::PopID();
        }
        if (!rzProfile_.empty()) { ImGui::Text("RZ profile: %s",rzProfile_.c_str()); if (ImGui::Button("Return to Native Cut")) rzProfile_.clear(); }
    }
    if (ImGui::CollapsingHeader("Mirror / Symmetry")) drawSymmetryContents();
    if (ImGui::CollapsingHeader("Extraction")) drawExtractContents();
    if (ImGui::CollapsingHeader("Visibility / Delete Hidden")) drawVisibilitySection();
    if (ImGui::CollapsingHeader("Lighting (Upstream)")) drawLightControls();
    if (ImGui::CollapsingHeader("Deformers (Upstream)")) drawDeformStack();
    ImGui::PopItemWidth();
}

bool App::runRzCut(const char* shape, const std::vector<ImVec2>& input, bool closed, bool flip) {
    if (rzProfile_.empty()) return false;
    const CanvasRect c = canvasRect();
    if (input.size()<2 || c.w<=0 || c.h<=0) return true;
    std::vector<ImVec2> path = input;
    if (std::string_view(shape)=="rect") {
        const auto a=input.front(),b=input.back(); path = {a,{b.x,a.y},b,{a.x,b.y}}; closed=true;
    }
    std::string points, matrix;
    char buf[64];
    for (const auto& p : path) {
        std::snprintf(buf,sizeof buf,"%s%.9g %.9g",points.empty()?"":" ",double((p.x-c.x)/c.w*2-1),double(1-(p.y-c.y)/c.h*2)); points+=buf;
    }
    const auto vp=partCamera().projection()*partCamera().view();
    for(int i=0;i<16;++i) { std::snprintf(buf,sizeof buf,"%s%.9g",i?" ":"",double(vp[i/4][i%4])); matrix+=buf; }
    std::string axes; if(symmetry_.x)axes+='x';if(symmetry_.y)axes+='y';if(symmetry_.z)axes+='z';
    runCommand(rzProfile_+"_profile",{{"points",points},{"view_proj",matrix},{"closed",closed},{"invert",flip},{"symmetry",axes}});
    return true;
}
} // namespace sf
