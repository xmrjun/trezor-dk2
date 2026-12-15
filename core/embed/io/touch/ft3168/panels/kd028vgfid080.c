/*
 * This file is part of the Trezor project, https://trezor.io/
 *
 * Copyright (c) SatoshiLabs
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>.
 */

#include <trezor_bsp.h>
#include <trezor_rtl.h>

#include "kd028vgfid080.h"

// Panel resolution and the centered, enlarged UI layer on it
#define PANEL_W 480
#define PANEL_H 640
#define LAYER_W (DISPLAY_RESX * DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN)
#define LAYER_H (DISPLAY_RESY * DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN)
#define LAYER_X0 ((PANEL_W - LAYER_W) / 2)
#define LAYER_Y0 ((PANEL_H - LAYER_H) / 2)

static uint16_t map_axis(uint16_t v, int origin, int size) {
  // Touches in the black border snap to the nearest UI edge
  int lv = (int)v - origin;
  if (lv < 0) {
    lv = 0;
  }
  int u = lv * DISPLAY_UPSCALE_DEN / DISPLAY_UPSCALE_NUM;
  return (uint16_t)MIN(u, size - 1);
}

void kd028vgfid080_touch_correction(uint16_t x, uint16_t y, uint16_t *x_new,
                                    uint16_t *y_new) {
#ifdef TOUCH_FLIP_XY
  // Controller reports the panel rotated by 180 degrees
  x = PANEL_W - 1 - MIN(x, PANEL_W - 1);
  y = PANEL_H - 1 - MIN(y, PANEL_H - 1);
#endif
  *x_new = map_axis(x, LAYER_X0, DISPLAY_RESX);
  *y_new = map_axis(y, LAYER_Y0, DISPLAY_RESY);
}
