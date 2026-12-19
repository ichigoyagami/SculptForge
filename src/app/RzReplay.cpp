// SPDX-License-Identifier: GPL-3.0-or-later
#include "app/App.h"
#include <algorithm>
#include <cmath>
namespace sf {
void App::rememberStrokePoint(float x, float y) {
    lastCanvasPoint_={x,y};
    if (replayPath_.size() >= 200000) return;
    const CanvasRect c = canvasRect();
    replayPath_.push_back({{(double(x)-c.x)/std::max(double(c.w),1.0),(double(y)-c.y)/std::max(double(c.h),1.0)},strokePressure(), inputMods()});
}

App::ReplaySettings App::captureReplaySettings(bool effectiveStroke) const {
    ReplaySettings s;
    s.modifierBrushes = uiPrefs_.modifierBrushes;
    s.dab = dabSettings();
    s.alongNormal = uiPrefs_.alongNormal;
    s.dab.recipe = nullptr;
    s.dab.alpha = nullptr;
    s.alpha = doc_.brushAlpha;
    if (const auto* recipe = effectiveStroke ? strokeRecipe() : activeRecipe()) s.recipe = *recipe;
    s.dyntopo = doc_.sculptor.dyntopo;
    s.material = doc_.paintMaterial;
    s.color = doc_.paintColor;
    s.focal = focalShift_;
    s.penSize = penSize_; s.penStrength = penStrength_;
    s.globalPressureSize = pressureSize_; s.globalPressureStrength = pressureStrength_;
    s.lazyRadius = lazyMouse_.radius;
    s.rgbIntensity = rgbIntensity_;
    s.paintMode = paintMode_;
    s.paintRgb = paintRgb_;
    s.customBrush = doc_.activeBrush;
    s.spray = spray_;
    s.jitterSeed = jitterSeed_;
    if (!effectiveStroke) {
        s.dab.strength = strength_;
        s.dab.smoothMode = SmoothMode(rzSmoothMode_);
        s.dab.smoothKeepVolume = smoothKeepVolume_;
        s.dab.brush = brush_;
        s.dab.invert = invertToggle_;
    }
    return s;
}

void App::applyReplaySettings(const ReplaySettings& s) {
    const auto& d = s.dab;
    uiPrefs_.modifierBrushes = s.modifierBrushes;
    brush_ = d.brush;
    rzBrush_ = d.rzBehavior;
    radiusPx_ = d.radiusPx;
    strength_ = d.strength;
    smoothStrength_ = d.smoothStrength;
    smoothKeepVolume_ = d.smoothKeepVolume;
    uiPrefs_.connectedOnly = d.connectedOnly;
    uiPrefs_.viewFalloff = d.viewFalloff;
    uiPrefs_.contactFacing = d.contactFacing;
    uiPrefs_.facingAngle = d.facingAngle;
    uiPrefs_.alongNormal = s.alongNormal;
    focalShift_ = s.focal;
    penSize_ = s.penSize; penStrength_ = s.penStrength;
    clayFollowStroke_ = d.followStroke;
    smoothPasses_ = d.smoothPasses;
    rzSmoothMode_ = int(d.smoothMode);
    clayDepth_ = d.clayDepth;
    damPinch_ = d.damPinch;
    maskStrength_ = d.maskStrength;
    smoothGroupBorders_ = d.smoothGroupBorders;
    alphaOptions_ = d.alphaOptions;
    worldSize_ = d.worldRadius > 0.0f;
    worldRadius_ = d.worldRadius;
    strokeCurve_ = d.pressureCurve;
    sprayScatter_ = d.sprayScatter;
    pressureSize_ = s.globalPressureSize;
    pressureStrength_ = s.globalPressureStrength;
    invertToggle_ = d.invert;
    frontFacesOnly_ = d.frontFacesOnly;
    strokeType_ = d.strokeType;
    symmetry_ = d.symmetry;
    doc_.brushAlpha = s.alpha;
    doc_.brushVdm = d.vdmOwner;
    doc_.activeBrush = s.customBrush;
    doc_.sculptor.dyntopo = s.dyntopo;
    doc_.paintMaterial = s.material;
    doc_.paintColor = s.color;
    paintMode_ = s.paintMode;
    paintRgb_ = s.paintRgb;
    rgbIntensity_ = s.rgbIntensity;
    lazyMouse_.radius = s.lazyRadius;
    spray_ = s.spray;
    jitterSeed_ = s.jitterSeed;
}

void App::replayLastStroke(bool recordedSettings) {
    // A key may arrive while the previous stroke is still finishing on the solver.
    if (strokeFinishing_) endStroke();
    if (drag_ != Drag::None) return;
    if (recordedSettings && !lastReplayCommand_.empty()) {
        const auto name = lastReplayCommand_;
        const auto args = lastReplayArgs_;
        replayingStroke_ = true;
        runCommand(name, args);
        replayingStroke_ = false;
        if (lastCommandOk_) status_ = "Replayed last action: " + name;
        return;
    }
    if (lastStrokePath_.empty() || (recordedSettings && !lastReplaySettings_)) return;
    const CanvasRect c = canvasRect();
    auto point = [&](const ReplaySample& p) { return glm::vec2(c.x+p.uv.x*c.w,c.y+p.uv.y*c.h)+replayOffset_; };
    const glm::vec2 start = point(lastStrokePath_.front());
    RayHit hit;
    if (!pick(start.x,start.y,hit)) {
        status_ = "Replay last stroke: its starting point is outside the active Part";
        return;
    }
    const auto selected = captureReplaySettings(false);
    const auto recorded = recordedSettings ? *lastReplaySettings_ : selected;
    applyReplaySettings(recorded);
    replaySettings_ = &recorded;
    replayingStroke_ = true;
    replayPressure_ = lastStrokePath_.front().pressure;
    replayMods_ = recordedSettings ? lastStrokePath_.front().mods : SDL_KMOD_NONE;
    if (recordedSettings && recorded.dab.mask) beginMaskStroke(start.x,start.y);
    else beginStroke(start.x,start.y,hit);
    if (drag_ == Drag::Stroke) {
        for (size_t i=1;i<lastStrokePath_.size();++i) {
            replayPressure_ = lastStrokePath_[i].pressure;
            replayMods_ = recordedSettings ? lastStrokePath_[i].mods : SDL_KMOD_NONE;
            const glm::vec2 p = point(lastStrokePath_[i]);
            strokeTo(p.x,p.y);
        }
        endStroke();
        status_ = "Replayed last stroke";
    }
    drag_ = Drag::None;
    replayPressure_ = -1.0f;
    replayMods_ = SDL_KMOD_NONE;
    replayingStroke_ = false;
    replaySettings_ = nullptr;
    applyReplaySettings(selected); // keep the brush/settings the user selected before pressing 1
}

} // namespace sf
