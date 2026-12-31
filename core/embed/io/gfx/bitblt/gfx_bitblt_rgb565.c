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

// Turning off the stack protector for this file improves
// the performance of drawing operations when called frequently.
#ifndef TREZOR_EMULATOR
#pragma GCC optimize("no-stack-protector")
#endif

#include <io/gfx_bitblt.h>

#if USE_DMA2D
#include <io/dma2d_bitblt.h>
#endif

volatile uint64_t g_gfx_cycles;

void gfx_rgb565_fill(const gfx_bitblt_t* bb) {
#if defined(USE_DMA2D) && !defined(TREZOR_EMULATOR)
  if (!dma2d_rgb565_fill(bb))
#endif
  {
    uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
    uint16_t height = bb->height;

    if (bb->src_alpha == 255) {
      while (height-- > 0) {
        for (int x = 0; x < bb->width; x++) {
          dst_ptr[x] = bb->src_fg;
        }
        dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      }
    } else {
      uint8_t alpha = bb->src_alpha;
      while (height-- > 0) {
        for (int x = 0; x < bb->width; x++) {
          dst_ptr[x] = gfx_color16_blend_a8(bb->src_fg, dst_ptr[x], alpha);
        }
        dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      }
    }
  }
}

void gfx_rgb565_copy_mono1p(const gfx_bitblt_t* bb) {
  uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
  uint8_t* src = (uint8_t*)bb->src_row;
  uint16_t src_ofs = bb->src_stride * bb->src_y + bb->src_x;
  uint16_t height = bb->height;

  uint16_t fg = gfx_color_to_color16(bb->src_fg);
  uint16_t bg = gfx_color_to_color16(bb->src_bg);

  while (height-- > 0) {
    for (int x = 0; x < bb->width; x++) {
      uint8_t mask = 1 << (7 - ((src_ofs + x) & 7));
      uint8_t data = src[(src_ofs + x) / 8];
      dst_ptr[x] = (data & mask) ? fg : bg;
    }
    dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
    src_ofs += bb->src_stride;
  }
}

void gfx_rgb565_copy_mono4(const gfx_bitblt_t* bb) {
#if defined(USE_DMA2D) && !defined(TREZOR_EMULATOR)
  if (!dma2d_rgb565_copy_mono4(bb))
#endif
  {
    const gfx_color16_t* gradient =
        gfx_color16_gradient_a4(bb->src_fg, bb->src_bg);

    uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
    uint8_t* src_row = (uint8_t*)bb->src_row;
    uint16_t height = bb->height;

    while (height-- > 0) {
      for (int x = 0; x < bb->width; x++) {
        uint8_t fg_data = src_row[(x + bb->src_x) / 2];
        uint8_t fg_lum = (x + bb->src_x) & 1 ? fg_data >> 4 : fg_data & 0xF;
        dst_ptr[x] = gradient[fg_lum];
      }
      dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      src_row += bb->src_stride / sizeof(*src_row);
    }
  }
}

void gfx_rgb565_copy_rgb565(const gfx_bitblt_t* bb) {
#if defined(USE_DMA2D) && !defined(TREZOR_EMULATOR)
  if (!dma2d_rgb565_copy_rgb565(bb))
#endif
  {
    uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
    uint16_t* src_ptr = (uint16_t*)bb->src_row + bb->src_x;
    uint16_t height = bb->height;

    while (height-- > 0) {
      for (int x = 0; x < bb->width; x++) {
        dst_ptr[x] = src_ptr[x];
      }
      dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      src_ptr += bb->src_stride / sizeof(*src_ptr);
    }
  }
}

// Adds an ordered dither pattern to a color, so that the bits lost in RGB565
// don't show as bands in smooth areas. Colors RGB565 can represent, black and
// white included, are not changed by it.
static inline gfx_color32_t dither_rgb565(gfx_color32_t color, int x, int y) {
  static const uint8_t bayer[8][8] = {
      {0, 32, 8, 40, 2, 34, 10, 42},   {48, 16, 56, 24, 50, 18, 58, 26},
      {12, 44, 4, 36, 14, 46, 6, 38},  {60, 28, 52, 20, 62, 30, 54, 22},
      {3, 35, 11, 43, 1, 33, 9, 41},   {51, 19, 59, 27, 49, 17, 57, 25},
      {15, 47, 7, 39, 13, 45, 5, 37},  {63, 31, 55, 23, 61, 29, 53, 21},
  };
  uint32_t t = bayer[y & 7][x & 7];
  // 0..7 for the 5-bit channels, 0..3 for green
  uint32_t add = ((t >> 3) * 0x00010001) | ((t >> 4) << 8);
  // Add all channels at once, saturate those that overflowed
  uint32_t sum = ((color & 0x7F7F7F7F) + add) ^ (color & 0x80808080);
  uint32_t overflow = (color & ~sum & 0x80808080) >> 7;
  return sum | (overflow * 0xFF);
}

void gfx_rgb565_copy_rgba8888(const gfx_bitblt_t* bb) {
  // Done by the CPU. The source may still be written by DMA2D (a slice from
  // the hardware JPEG decoder) and so may be the destination.
  gfx_bitblt_wait();

  uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
  const uint32_t* src_ptr = (const uint32_t*)bb->src_row + bb->src_x;
  uint16_t height = bb->height;
  // The row in the frame buffer (plus a constant), so that the pattern
  // continues from slice to slice and in partial redraws
  int y = bb->dst_stride ? (uintptr_t)bb->dst_row / bb->dst_stride : 0;

  while (height-- > 0) {
    for (int x = 0; x < bb->width; x++) {
      dst_ptr[x] = gfx_color32_to_color16(dither_rgb565(
          src_ptr[x << bb->src_downscale], bb->dst_x + x, y));
    }
    y++;
    dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
    src_ptr += (bb->src_stride / sizeof(*src_ptr)) << bb->src_downscale;
  }
}

void gfx_rgb565_blend_mono4(const gfx_bitblt_t* bb) {
#if defined(USE_DMA2D) && !defined(TREZOR_EMULATOR)
  if (!dma2d_rgb565_blend_mono4(bb))
#endif
  {
    uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
    uint8_t* src_row = (uint8_t*)bb->src_row;
    uint16_t height = bb->height;

    while (height-- > 0) {
      for (int x = 0; x < bb->width; x++) {
        uint8_t fg_data = src_row[(x + bb->src_x) / 2];
        uint8_t fg_alpha = (x + bb->src_x) & 1 ? fg_data >> 4 : fg_data & 0x0F;
        fg_alpha = fg_alpha * bb->src_alpha / 15;
        dst_ptr[x] = gfx_color16_blend_a8(
            bb->src_fg, gfx_color16_to_color(dst_ptr[x]), fg_alpha);
      }
      dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      src_row += bb->src_stride / sizeof(*src_row);
    }
  }
}

void gfx_rgb565_blend_mono8(const gfx_bitblt_t* bb) {
#if defined(USE_DMA2D) && !defined(TREZOR_EMULATOR)
  if (!dma2d_rgb565_blend_mono8(bb))
#endif
  {
    uint16_t* dst_ptr = (uint16_t*)bb->dst_row + bb->dst_x;
    uint8_t* src_ptr = (uint8_t*)bb->src_row + bb->src_x;
    uint16_t height = bb->height;

    while (height-- > 0) {
      for (int x = 0; x < bb->width; x++) {
        uint8_t fg_alpha = src_ptr[x];
        dst_ptr[x] = gfx_color16_blend_a8(
            bb->src_fg, gfx_color16_to_color(dst_ptr[x]), fg_alpha);
      }
      dst_ptr += bb->dst_stride / sizeof(*dst_ptr);
      src_ptr += bb->src_stride / sizeof(*src_ptr);
    }
  }
}
