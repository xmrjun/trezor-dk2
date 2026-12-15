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

#ifdef KERNEL_MODE
#include <trezor_bsp.h>
#include <trezor_rtl.h>

#include <sys/systick.h>

#include "kd028vgfid080.h"

#include "../../display_internal.h"

// One ST7701S command: `len` parameter bytes, then wait `delay_ms`
typedef struct {
  uint8_t cmd;
  uint8_t len;
  uint8_t delay_ms;
  uint8_t data[16];
} panel_cmd_t;

// Init sequence supplied by the panel vendor for the KD028 2-lane MIPI module
// (hw/wallet/xw1/datasheets/KD028_ST7701S_MIPI_2lane_init.txt), unchanged.
// The hardware reset that precedes it is done by display_init_ll().
static const panel_cmd_t panel_init_seq[] = {
    // Command2 BK3: 0xEF
    {0xFF, 5, 0, {0x77, 0x01, 0x00, 0x00, 0x13}},
    {0xEF, 1, 0, {0x08}},
    // Command2 BK0: display line setting, porch, inversion, gamma
    {0xFF, 5, 0, {0x77, 0x01, 0x00, 0x00, 0x10}},
    {0xC0, 2, 0, {0x4F, 0x00}},
    {0xC1, 2, 0, {0x10, 0x0C}},
    {0xC2, 2, 0, {0x07, 0x14}},
    {0xCC, 1, 0, {0x10}},
    {0xB0,
     16,
     0,
     {0x0A, 0x18, 0x1E, 0x12, 0x16, 0x0C, 0x0E, 0x0D, 0x0C, 0x29, 0x06, 0x14,
      0x13, 0x29, 0x33, 0x1C}},
    {0xB1,
     16,
     0,
     {0x0A, 0x19, 0x21, 0x0A, 0x0C, 0x00, 0x0C, 0x03, 0x03, 0x23, 0x01, 0x0E,
      0x0C, 0x27, 0x2B, 0x1C}},
    // Command2 BK1: power control
    {0xFF, 5, 0, {0x77, 0x01, 0x00, 0x00, 0x11}},
    {0xB0, 1, 0, {0x5D}},
    {0xB1, 1, 0, {0x63}},
    {0xB2, 1, 0, {0x84}},
    {0xB3, 1, 0, {0x80}},
    {0xB5, 1, 0, {0x4D}},
    {0xB7, 1, 0, {0x85}},
    {0xB8, 1, 0, {0x20}},
    {0xC1, 1, 0, {0x78}},
    {0xC2, 1, 0, {0x78}},
    {0xD0, 1, 0, {0x88}},
    // GIP (gate driver timing)
    {0xE0, 3, 0, {0x00, 0x00, 0x02}},
    {0xE1,
     11,
     0,
     {0x06, 0xA0, 0x08, 0xA0, 0x05, 0xA0, 0x07, 0xA0, 0x00, 0x44, 0x44}},
    {0xE2,
     12,
     0,
     {0x20, 0x20, 0x44, 0x44, 0x96, 0xA0, 0x00, 0x00, 0x96, 0xA0, 0x00, 0x00}},
    {0xE3, 4, 0, {0x00, 0x00, 0x22, 0x22}},
    {0xE4, 2, 0, {0x44, 0x44}},
    {0xE5,
     16,
     0,
     {0x0D, 0x91, 0x0A, 0xA0, 0x0F, 0x93, 0x0A, 0xA0, 0x09, 0x8D, 0x0A, 0xA0,
      0x0B, 0x8F, 0x0A, 0xA0}},
    {0xE6, 4, 0, {0x00, 0x00, 0x22, 0x22}},
    {0xE7, 2, 0, {0x44, 0x44}},
    {0xE8,
     16,
     0,
     {0x0C, 0x90, 0x0A, 0xA0, 0x0E, 0x92, 0x0A, 0xA0, 0x08, 0x8C, 0x0A, 0xA0,
      0x0A, 0x8E, 0x0A, 0xA0}},
    {0xE9, 2, 0, {0x36, 0x00}},
    {0xEB, 7, 0, {0x00, 0x01, 0xE4, 0xE4, 0x44, 0x88, 0x40}},
    {0xED,
     16,
     0,
     {0xFF, 0x45, 0x67, 0xFA, 0x01, 0x2B, 0xCF, 0xFF, 0xFF, 0xFC, 0xB2, 0x10,
      0xAF, 0x76, 0x54, 0xFF}},
    {0xEF, 6, 0, {0x10, 0x0D, 0x04, 0x08, 0x3F, 0x1F}},
    // Back to Command1
    {0xFF, 5, 0, {0x77, 0x01, 0x00, 0x00, 0x00}},
    // Sleep out
    {0x11, 0, 120, {0}},
    // Memory access control: default scan direction
    {0x36, 1, 0, {0x00}},
    // Tearing effect line on (V-blank only); TE is not wired on xw1
    {0x35, 1, 0, {0x00}},
    // Display on
    {0x29, 0, 20, {0}},
};

static bool panel_write(display_driver_t *drv, const panel_cmd_t *c) {
  HAL_StatusTypeDef ret;

  if (c->len == 0) {
    ret = HAL_DSI_ShortWrite(&drv->hlcd_dsi, 0, DSI_DCS_SHORT_PKT_WRITE_P0,
                             c->cmd, 0x00);
  } else if (c->len == 1) {
    ret = HAL_DSI_ShortWrite(&drv->hlcd_dsi, 0, DSI_DCS_SHORT_PKT_WRITE_P1,
                             c->cmd, c->data[0]);
  } else {
    // HAL takes a non-const pointer but only reads the parameters
    ret = HAL_DSI_LongWrite(&drv->hlcd_dsi, 0, DSI_DCS_LONG_PKT_WRITE, c->len,
                            c->cmd, (uint8_t *)c->data);
  }

  if (ret != HAL_OK) {
    return false;
  }

  if (c->delay_ms > 0) {
    systick_delay_ms(c->delay_ms);
  }

  return true;
}

bool panel_init(display_driver_t *drv) {
  for (size_t i = 0; i < ARRAY_LENGTH(panel_init_seq); i++) {
    if (!panel_write(drv, &panel_init_seq[i])) {
      return false;
    }
  }
  return true;
}

#ifdef USE_SUSPEND
bool panel_suspend(display_driver_t *drv) {
  // Display off, then sleep in (vendor EnterSleep()); display_init_ll()
  // resets the panel on resume.
  static const panel_cmd_t seq[] = {
      {0x28, 0, 10, {0}},
      {0x10, 0, 120, {0}},
  };

  for (size_t i = 0; i < ARRAY_LENGTH(seq); i++) {
    if (!panel_write(drv, &seq[i])) {
      return false;
    }
  }
  return true;
}
#endif  // USE_SUSPEND

#endif  // KERNEL_MODE
