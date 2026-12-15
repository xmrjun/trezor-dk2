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

// Kedakang KD028VGFID080-C026A on the xw1 board: 2.8" 480x640 IPS, ST7701S
// controller, 2-lane MIPI DSI video mode. Timings from the vendor's init file
// (hw/wallet/xw1/datasheets/KD028_ST7701S_MIPI_2lane_init.txt): 21 MHz pixel
// clock, 60 Hz.

#define REFRESH_RATE_SCALING_SUPPORTED 0

// DSI PLL configuration (lane byte clock, TX escape clock), same lane rate as
// the Safe 7 panel (also an ST7701S): 62 MHz lane byte clock = 496 Mbit/s per
// lane, enough for 480x640x24 bpp at 60 Hz over two lanes (~256 Mbit/s each).
// DSI_LANE_BYTE_CLOCK_HZ = (((HSE_VALUE / PLL_DSI_IDF) * 2 * PLL_DSI_NDIV) /
// PLL_DSI_ODF) / 8
#define DSI_LANE_BYTE_CLOCK_HZ 62000000UL  // PLL DSI
// 16 MHz HSE / 2 = 8 MHz PLL input (Safe 7: 32 MHz / 4)
#define PLL_DSI_IDF 2
#define PLL_DSI_NDIV \
  ((DSI_LANE_BYTE_CLOCK_HZ * 8 * PLL_DSI_ODF * PLL_DSI_IDF) / (2 * HSE_VALUE))
#define PLL_DSI_ODF 2
#define DSI_DPHY_FRANGE DSI_DPHY_FRANGE_450MHZ_510MHZ
#define DSI_TX_ESCAPE_CLK_DIV 4  // 15.5MHz, ~7.75MHz (in LP)

// DSI PHY timing parameters configuration
#define PHY_LP_OFFSET PHY_LP_OFFSSET_0_CLKP  // LPXO - no offset
// RM0456 Table 445. HS2LP and LP2HS values vs. band frequency (MHz)
#define PHY_TIMER_CLK_HS2LP 11
#define PHY_TIMER_CLK_LP2HS 40
#define PHY_TIMER_DATA_HS2LP 12
#define PHY_TIMER_DATA_LP2HS 23

// The xw1 PCB crosses P and N of every DSI lane (the panel connector is
// mirrored, see hw/wallet/xw1 README 5.1): swap them back in the D-PHY.
#define PANEL_DSI_SWAP_LANE_PINS 1

// LTDC PLL3 configuration (pixel clock and lane byte clock at the beginning of
// initialization)
// LTDC_PIXEL_CLOCK_HZ = ((HSE_VALUE / PLL3_M) * PLL3_N) / PLL3_R
#define LTDC_PIXEL_CLOCK_HZ 21333333UL  // Output of PLL3R
// 4MHz is used as PLL3 block input clock
#define PLL3_M (HSE_VALUE / 4000000UL)
#define PLL3_N 128  // VCO 512 MHz
#define PLL3_P 8    // 64 MHz, DSI byte clock until the D-PHY PLL takes over
#define PLL3_Q 8    // Not used output clock branch
#define PLL3_R 24   // 21.33 MHz pixel clock

// DSI lane byte clock to LTDC pixel clock ratio (floating point)
#define LANE_BYTE_2_PIXEL_CLK_RATIO \
  ((float)DSI_LANE_BYTE_CLOCK_HZ / (float)LTDC_PIXEL_CLOCK_HZ)

// Display timing parameters (vendor init file): 524 x 678 total, 60.05 Hz
#define HSYNC 2   // Horizontal Sync
#define HBP 20    // Horizontal Back Porch
#define HACT 480  // Horizontal Active Time
#define HFP 22    // Horizontal Front Porch

#define VSYNC 2   // Vertical Sync
#define VBP 16    // Vertical Back Porch
#define VACT 640  // Vertical Active Time
#define VFP 20    // Vertical Front Porch

#define PANEL_DSI_MODE DSI_VID_MODE_BURST
#define PANEL_DSI_LANES DSI_TWO_DATA_LANES
#define PANEL_DSI_COLOR_CODING DSI_RGB888

#define PANEL_LTDC_PIXEL_FORMAT LTDC_PIXEL_FORMAT_RGB565

#define LCD_WIDTH 480
#define LCD_HEIGHT 640

// The UI (DISPLAY_RESX x DISPLAY_RESY = 380x520) is enlarged by
// DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN (board header, 6/5 = 456x624) and
// centered, leaving a thin black border. The UI draws into frame buffer 1;
// display_refresh() scales it into frame buffer 0, the only buffer scanned by
// LTDC.
#define PANEL_UPSCALED 1

// LTDC layer: the enlarged UI, centered on the panel
#define LAYER_WIDTH (DISPLAY_RESX * DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN)
#define LAYER_HEIGHT (DISPLAY_RESY * DISPLAY_UPSCALE_NUM / DISPLAY_UPSCALE_DEN)
#define LCD_X_OFFSET ((LCD_WIDTH - LAYER_WIDTH) / 2)
#define LCD_Y_OFFSET ((LCD_HEIGHT - LAYER_HEIGHT) / 2)

// Size of the physical frame buffer in bytes (RGB565), big enough for both
// the LTDC layer and the frame the UI draws into
#define PHYSICAL_FRAME_BUFFER_SIZE (LAYER_WIDTH * LAYER_HEIGHT * 2)

// Pitch (in pixels) of the frame buffer the UI draws into
#define FRAME_BUFFER_PIXELS_PER_LINE DISPLAY_RESX

// Size of the virtual frame buffer in bytes
#define VIRTUAL_FRAME_BUFFER_SIZE PHYSICAL_FRAME_BUFFER_SIZE
