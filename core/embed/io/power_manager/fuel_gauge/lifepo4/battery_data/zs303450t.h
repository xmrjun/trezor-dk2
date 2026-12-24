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

/**
 * Battery Data: ZONCELL 303450T (xw1)
 * Chemistry: Li-Po (LiCoO2), 4.2 V, 500 mAh nominal
 *
 * NOT characterized: fitted to a typical Li-Po OCV curve (25 C, rested),
 * same curve at all temperatures, estimated capacity and internal
 * resistance (cell + protection board + wires). Replace with measured data.
 */

#pragma once

#include <trezor_types.h>

#define BATTERY_ZS303450T_NUM_TEMP_POINTS 3

#define BATTERY_ZS303450T_SOC_BREAKPOINT_1 0.15f
#define BATTERY_ZS303450T_SOC_BREAKPOINT_2 0.60f

static const float BATTERY_ZS303450T_TEMP_POINTS_DISCHG[BATTERY_ZS303450T_NUM_TEMP_POINTS] = {0.000000f, 25.000000f, 45.000000f};

static const float BATTERY_ZS303450T_TEMP_POINTS_CHG[BATTERY_ZS303450T_NUM_TEMP_POINTS] = {0.000000f, 25.000000f, 45.000000f};

// Internal resistance [ohm] = (a + b*t)/(c + d*t)
static const float BATTERY_ZS303450T_R_INT_PARAMS[4] = {0.350000f, 0.001556f, 1.000000f, 0.022220f};

// {m, b, a1, b1, c1, d1, a3, b3, c3, d3}
static const float BATTERY_ZS303450T_OCV_DISCHARGE_PARAMS[BATTERY_ZS303450T_NUM_TEMP_POINTS][10] = {
    {0.378182f, 3.655182f, 0.096528f, 3.792572f, 0.029264f, 1.000000f, 10.260085f, -2.505189f, 2.855736f, -1.000000f},  // 0 C
    {0.378182f, 3.655182f, 0.096528f, 3.792572f, 0.029264f, 1.000000f, 10.260085f, -2.505189f, 2.855736f, -1.000000f},  // 25 C
    {0.378182f, 3.655182f, 0.096528f, 3.792572f, 0.029264f, 1.000000f, 10.260085f, -2.505189f, 2.855736f, -1.000000f},  // 45 C
};

// {m, b, a1, b1, c1, d1, a3, b3, c3, d3}
static const float BATTERY_ZS303450T_OCV_CHARGE_PARAMS[BATTERY_ZS303450T_NUM_TEMP_POINTS][10] = {
    {0.378182f, 3.665182f, 0.096820f, 3.802572f, 0.029264f, 1.000000f, 10.297469f, -2.513369f, 2.858280f, -1.000000f},  // 0 C
    {0.378182f, 3.665182f, 0.096820f, 3.802572f, 0.029264f, 1.000000f, 10.297469f, -2.513369f, 2.858280f, -1.000000f},  // 25 C
    {0.378182f, 3.665182f, 0.096820f, 3.802572f, 0.029264f, 1.000000f, 10.297469f, -2.513369f, 2.858280f, -1.000000f},  // 45 C
};

// Capacity [mAh] {discharge, charge}
static const float BATTERY_ZS303450T_CAPACITY[BATTERY_ZS303450T_NUM_TEMP_POINTS][2] = {
    {400.000000f, 380.000000f},  // 0 C
    {480.000000f, 480.000000f},  // 25 C
    {490.000000f, 490.000000f},  // 45 C
};
