// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include "core/Sculpt.h"
#include <string_view>
namespace sf {
inline const char* rzBrushName(BrushType type) {
    switch (type) {
    case BrushType::Clay: return "RZClay";
    case BrushType::ClayBlock: return "RZClayBuildUp";
    case BrushType::Smooth: return "RZSmooth";
    case BrushType::SharpCrease: return "RZDamStandard";
    default: return "RZBrush";
    }
}
inline const char* rzBrushAction(BrushType type) {
    switch (type) {
    case BrushType::Clay: return "rz.clay";
    case BrushType::ClayBlock: return "rz.clay_buildup";
    case BrushType::Smooth: return "rz.smooth";
    case BrushType::SharpCrease: return "rz.dam_standard";
    default: return "";
    }
}
inline int rzBrushTypeOfAction(std::string_view id) {
    for (auto t : {BrushType::Clay, BrushType::ClayBlock, BrushType::Smooth, BrushType::SharpCrease})
        if (id == rzBrushAction(t)) return int(t);
    return -1;
}
} // namespace sf
