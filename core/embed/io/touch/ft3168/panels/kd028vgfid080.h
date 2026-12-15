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

#pragma once

#include <trezor_types.h>

// Maps FT5436 panel coordinates (480x640) to UI coordinates: the UI is shown
// enlarged by DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN and centered (see the
// kd028vgfid080 display panel header).
void kd028vgfid080_touch_correction(uint16_t x, uint16_t y, uint16_t *x_new,
                                    uint16_t *y_new);
