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

#ifdef SECURE_MODE

/**
 * @brief Configure MCU option bytes to the expected secure values if needed.
 *
 * @return sectrue if option bytes were already correctly configured and no
 * changes were required; returns secfalse if the routine had to update the
 * option bytes (a reset/relaunch may follow as part of the procedure).
 */
secbool option_bytes_configure(void);

/**
 * @brief Perform a sanity check on OEM key lock status bits to ensure OEM keys
 * are not programmed (should be 0xFFFFFFFF).
 *
 * Triggers a panic via ensure() if a key is detected as set.
 */
void option_bytes_check_oem_keys(void);

/**
 * @brief dk2: current RDP level byte (0xAA Level 0, 0x55 Level 0.5,
 * 0xCC Level 2, anything else Level 1).
 */
uint8_t option_bytes_rdp_level(void);
#define OPTION_BYTES_RDP_LEVEL_0 0xAA

/**
 * @brief dk2: regress RDP to Level 0 with TrustZone off. Erases the whole
 * flash, SRAM2 and backup registers; does not return.
 */
void __attribute__((noreturn)) option_bytes_rdp_regression(void);

/**
 * @brief xw1: RDP Level 1 -> Level 0 keeping TrustZone on, for the one-off
 * XW_RDP_REGRESS secmon build. Does nothing at Level 0. On any flash error
 * it stops with the status and option registers in the error message
 * instead of hanging. On success the whole flash is erased.
 */
void option_bytes_xw_rdp_regress(void);

#endif  // SECURE_MODE
