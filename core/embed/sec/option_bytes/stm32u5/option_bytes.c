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
#include <trezor_model.h>
#include <trezor_rtl.h>

#ifdef SECURE_MODE

#include <sec/option_bytes.h>
#include <sys/flash.h>

#pragma GCC optimize( \
    "no-stack-protector")  // applies to all functions in this file

// dk2: the RDP level is never set here. We lock to Level 1 by hand
// (STM32_Programmer_CLI -ob rdp=0xBB) and leave it with a regression, which
// erases the whole flash (option_bytes_rdp_regression() or the debugger).
// The boardloader keeps whatever level the chip has: forcing Level 0 on a
// Level 1 chip would itself be a regression and erase everything on every
// boot. Level 2 (permanent) is never written. Stock PRODUCTION builds write
// Level 2 on first boot, so they are refused here altogether.
#if PRODUCTION
#error "dk2: PRODUCTION would lock the chip to RDP Level 2 (irreversible)"
#endif

#ifdef VDD_3V3
// BOR LEVEL 0: Reset level threshold is around 2.8 V
#define WANT_BOR_LEVEL (OB_BOR_LEVEL_4)
#elif VDD_1V8
// BOR LEVEL 0: Reset level threshold is around 1.7 V
#define WANT_BOR_LEVEL (OB_BOR_LEVEL_0)
#else
#error "VDD_3V3 or VDD_1V8 must be defined"
#endif

#if defined STM32U5A9xx || defined STM32U5G9xx || defined STM32U5A5xx
#define WRP_DEFAULT_VALUE 0xFF00FFFF
#define SEC_WM1R1_DEFAULT_VALUE 0xFF00FF00
#define SEC_WM1R2_DEFAULT_VALUE 0x7F007F00
#define SEC_AREA_2_PAGE_START 0xFF
#define SEC_AREA_2_PAGE_END 0x00
#elif defined STM32U585xx
#define WRP_DEFAULT_VALUE 0xFF80FFFF
#define SEC_WM1R1_DEFAULT_VALUE 0xFF80FF80
#define SEC_WM1R2_DEFAULT_VALUE 0x7F807F80
#define SEC_AREA_2_PAGE_START 0x7F
#define SEC_AREA_2_PAGE_END 0x00
#else
#error Unknown MCU
#endif

_Static_assert(SECRET_SECTOR_START == 0, "secret sector start must be 0");
#define SEC_AREA_1_PAGE_START SECRET_SECTOR_START
#define HDP_AREA_1_PAGE_END SECRET_SECTOR_END
#define SEC_AREA_1_PAGE_END BOARDLOADER_SECTOR_END

#define WRP_LOCKED_VALUE                                       \
  ((WRP_DEFAULT_VALUE &                                        \
    ~(FLASH_WRP1AR_UNLOCK_Msk | FLASH_WRP1AR_WRP1A_PSTRT_Msk | \
      FLASH_WRP1AR_WRP1A_PEND_Msk)) |                          \
   (WANT_WRP_PAGE_START << FLASH_WRP1AR_WRP1A_PSTRT_Pos) |     \
   (WANT_WRP_PAGE_END << FLASH_WRP1AR_WRP1A_PEND_Pos))

#define FLASH_OPTR_VALUE                                                \
  (FLASH_OPTR_TZEN | FLASH_OPTR_PA15_PUPEN | FLASH_OPTR_nBOOT0 |        \
   FLASH_OPTR_SRAM3_ECC | FLASH_OPTR_DUALBANK | FLASH_OPTR_WWDG_SW |    \
   FLASH_OPTR_IWDG_STOP | FLASH_OPTR_IWDG_STDBY | FLASH_OPTR_IWDG_SW |  \
   FLASH_OPTR_SRAM_RST | FLASH_OPTR_nRST_SHDW | FLASH_OPTR_nRST_STDBY | \
   FLASH_OPTR_nRST_STOP | WANT_BOR_LEVEL)

#define FALSH_SECBOOTADD0R_VALUE \
  ((BOARDLOADER_START & 0xFFFFFF80) | FLASH_SECBOOTADD0R_BOOT_LOCK | 0x7C)

#define FLASH_SECWM1R1_VALUE                                  \
  (SEC_AREA_1_PAGE_START << FLASH_SECWM1R1_SECWM1_PSTRT_Pos | \
   SEC_AREA_1_PAGE_END << FLASH_SECWM1R1_SECWM1_PEND_Pos |    \
   SEC_WM1R1_DEFAULT_VALUE)
#define FLASH_SECWM1R2_VALUE                             \
  (HDP_AREA_1_PAGE_END << FLASH_SECWM1R2_HDP1_PEND_Pos | \
   FLASH_SECWM1R2_HDP1EN | SEC_WM1R2_DEFAULT_VALUE)

#define FLASH_SECWM2R1_VALUE                                  \
  (SEC_AREA_2_PAGE_START << FLASH_SECWM1R1_SECWM1_PSTRT_Pos | \
   SEC_AREA_2_PAGE_END << FLASH_SECWM1R1_SECWM1_PEND_Pos |    \
   SEC_WM1R1_DEFAULT_VALUE)
#define FLASH_SECWM2R2_VALUE (SEC_WM1R2_DEFAULT_VALUE)

#define FLASH_STATUS_ALL_FLAGS \
  (FLASH_NSSR_PGSERR | FLASH_NSSR_PGAERR | FLASH_NSSR_WRPERR | FLASH_NSSR_EOP)

static uint32_t flash_wait_and_clear_status_flags(void) {
  while (FLASH->NSSR & FLASH_NSSR_BSY);  // wait for all previous flash
                                         // operations to complete

  uint32_t result =
      FLASH->NSSR & FLASH_STATUS_ALL_FLAGS;  // get the current status flags
  FLASH->NSSR |= FLASH_STATUS_ALL_FLAGS;     // clear all status flags

#if defined(__ARM_FEATURE_CMSE) && (__ARM_FEATURE_CMSE == 3U)
  while (FLASH->SECSR & FLASH_SECSR_BSY);  // wait for all previous flash
                                           // operations to complete
  result |=
      FLASH->SECSR & FLASH_STATUS_ALL_FLAGS;  // get the current status flags
  FLASH->SECSR |= FLASH_STATUS_ALL_FLAGS;     // clear all status flags
#endif
  return result;
}

static secbool flash_check_option_bytes(void) {
  flash_wait_and_clear_status_flags();
  // check values stored in flash interface registers
  // dk2: everything but the RDP level, see the top of the file
  if ((FLASH->OPTR & ~FLASH_OPTR_RDP_Msk) != FLASH_OPTR_VALUE) {
    return secfalse;
  }

  if (FLASH->SECBOOTADD0R != FALSH_SECBOOTADD0R_VALUE) {
    return secfalse;
  }

#if PRODUCTION
  if (FLASH->WRP1AR != WRP_LOCKED_VALUE) {
    return secfalse;
  }
#else
  if (FLASH->WRP1AR != WRP_DEFAULT_VALUE) {
    return secfalse;
  }
#endif

  if (FLASH->WRP1BR != WRP_DEFAULT_VALUE) {
    return secfalse;
  }
  if (FLASH->WRP2AR != WRP_DEFAULT_VALUE) {
    return secfalse;
  }
  if (FLASH->WRP2BR != WRP_DEFAULT_VALUE) {
    return secfalse;
  }

  if (FLASH->SECWM1R1 != FLASH_SECWM1R1_VALUE) {
    return secfalse;
  }
  if (FLASH->SECWM1R2 != FLASH_SECWM1R2_VALUE) {
    return secfalse;
  }
  if (FLASH->SECWM2R1 != FLASH_SECWM2R1_VALUE) {
    return secfalse;
  }
  if (FLASH->SECWM2R2 != FLASH_SECWM2R2_VALUE) {
    return secfalse;
  }

  return sectrue;
}

static void flash_lock_option_bytes(void) {
  FLASH->NSCR |= FLASH_NSCR_OPTLOCK;  // lock the option bytes
}

static void flash_unlock_option_bytes(void) {
  if ((FLASH->NSCR & FLASH_NSCR_OPTLOCK) == 0) {
    return;  // already unlocked
  }
  // reference RM0090 section 3.7.2
  // write the special sequence to unlock
  FLASH->OPTKEYR = FLASH_OPTKEY1;
  FLASH->OPTKEYR = FLASH_OPTKEY2;
  while (FLASH->NSCR & FLASH_NSCR_OPTLOCK);  // wait until the flash option
                                             // control register is unlocked
}

static uint32_t flash_set_option_bytes(void) {
  if (flash_unlock_write() != sectrue) {
    return 0;
  }
  flash_wait_and_clear_status_flags();
  flash_unlock_option_bytes();
  flash_wait_and_clear_status_flags();

  FLASH->SECBOOTADD0R = FALSH_SECBOOTADD0R_VALUE;

  FLASH->SECWM1R1 = FLASH_SECWM1R1_VALUE;
  FLASH->SECWM1R2 = FLASH_SECWM1R2_VALUE;

  FLASH->SECWM2R1 = FLASH_SECWM2R1_VALUE;
  FLASH->SECWM2R2 = FLASH_SECWM2R2_VALUE;

#if PRODUCTION
  FLASH->WRP1AR = WRP_LOCKED_VALUE;
#else
  FLASH->WRP1AR = WRP_DEFAULT_VALUE;
#endif
  FLASH->WRP1BR = WRP_DEFAULT_VALUE;
  FLASH->WRP2AR = WRP_DEFAULT_VALUE;
  FLASH->WRP2BR = WRP_DEFAULT_VALUE;

  // Set the OEM keys to the default value
  // In case these are for any reason set, we will reset them to the default
  // while locking the device, to ensure that there is no ability to reverse the
  // RDP. These keys are write-only, so the only way to check that the keys are
  // not set is through OEMxLOCK bits in FLASH->NSSR register. These bits are
  // unset only if the keys are written to 0xFFFFFFFF.
  FLASH->OEM1KEYR1 = 0xFFFFFFFF;
  FLASH->OEM1KEYR2 = 0xFFFFFFFF;
  FLASH->OEM2KEYR1 = 0xFFFFFFFF;
  FLASH->OEM2KEYR2 = 0xFFFFFFFF;

  // dk2: keep the current RDP level, see the top of the file
  FLASH->OPTR = FLASH_OPTR_VALUE | (FLASH->OPTR & FLASH_OPTR_RDP_Msk);

  FLASH_WaitForLastOperation(HAL_MAX_DELAY);

  FLASH->NSCR |= FLASH_NSCR_OPTSTRT;
  uint32_t result =
      flash_wait_and_clear_status_flags();  // wait until changes are committed

  FLASH_WaitForLastOperation(HAL_MAX_DELAY);

  FLASH->NSCR |= FLASH_NSCR_OBL_LAUNCH;  // begin committing changes to flash
  result =
      flash_wait_and_clear_status_flags();  // wait until changes are committed
  flash_lock_option_bytes();

  if (flash_lock_write() != sectrue) {
    return 0;
  }
  return result;
}

uint8_t option_bytes_rdp_level(void) {
  return (FLASH->OPTR & FLASH_OPTR_RDP_Msk) >> FLASH_OPTR_RDP_Pos;
}

void option_bytes_rdp_regression(void) {
  // dk2: back to RDP Level 0 with TrustZone off. The option byte loading
  // that follows erases ALL flash (boardloader, bootloader, firmware,
  // storage), SRAM2 and the backup registers; the chip comes back empty and
  // has to be flashed over SWD again. Needs the OEM1 key unset, which
  // flash_set_option_bytes() makes sure of. TZEN can only be cleared
  // together with such a regression.
  ensure(flash_unlock_write(), "flash unlock failed");
  flash_wait_and_clear_status_flags();
  flash_unlock_option_bytes();
  flash_wait_and_clear_status_flags();

  FLASH->OPTR = (FLASH->OPTR & ~(FLASH_OPTR_RDP_Msk | FLASH_OPTR_TZEN)) |
                (OB_RDP_LEVEL_0 << FLASH_OPTR_RDP_Pos);
  FLASH_WaitForLastOperation(HAL_MAX_DELAY);

  FLASH->NSCR |= FLASH_NSCR_OPTSTRT;
  flash_wait_and_clear_status_flags();
  FLASH_WaitForLastOperation(HAL_MAX_DELAY);

  FLASH->NSCR |= FLASH_NSCR_OBL_LAUNCH;  // resets, the regression runs now
  for (;;) {
  }
}

static void xw_hex32(char *dst, uint32_t v) {
  for (int i = 0; i < 8; i++) {
    dst[i] = "0123456789ABCDEF"[(v >> (28 - 4 * i)) & 0xF];
  }
}

// Stops with "RDP <tag> NS=<NSSR> SC=<SECSR> OP=<OPTR>" on screen.
static void __attribute__((noreturn))
xw_rdp_fail(char tag, uint32_t nssr, uint32_t secsr) {
  static char msg[] = "RDP ? NS=........ SC=........ OP=........";
  msg[4] = tag;
  xw_hex32(&msg[9], nssr);
  xw_hex32(&msg[21], secsr);
  xw_hex32(&msg[33], FLASH->OPTR);
  error_shutdown(msg);
}

// Error bits of NSSR/SECSR (BSY, EOP and the read-only lock flags left out)
#define XW_FLASH_ERR_FLAGS 0x000020FAU

void option_bytes_xw_rdp_regress(void) {
  if ((FLASH->OPTR & FLASH_OPTR_RDP_Msk) ==
      (OB_RDP_LEVEL_0 << FLASH_OPTR_RDP_Pos)) {
    return;  // already Level 0
  }

  if (flash_unlock_write() != sectrue) {
    xw_rdp_fail('U', FLASH->NSSR, FLASH->SECSR);
  }
  while (FLASH->NSSR & FLASH_NSSR_BSY);
  FLASH->NSSR = FLASH->NSSR & XW_FLASH_ERR_FLAGS;  // write 1 to clear
  FLASH->SECSR = FLASH->SECSR & XW_FLASH_ERR_FLAGS;
  flash_unlock_option_bytes();

  // RDP byte only: 0xAA (Level 0). TZEN and every other bit stay as they are.
  uint32_t optr = (FLASH->OPTR & ~FLASH_OPTR_RDP_Msk) |
                  (OB_RDP_LEVEL_0 << FLASH_OPTR_RDP_Pos);
  FLASH->OPTR = optr;
  if ((FLASH->OPTR & FLASH_OPTR_RDP_Msk) !=
      (OB_RDP_LEVEL_0 << FLASH_OPTR_RDP_Pos)) {
    xw_rdp_fail('W', FLASH->NSSR, FLASH->SECSR);  // write did not stick
  }

  FLASH->NSCR |= FLASH_NSCR_OPTSTRT;
  while (FLASH->NSSR & FLASH_NSSR_BSY);
  uint32_t nssr = FLASH->NSSR;
  uint32_t secsr = FLASH->SECSR;
  if (((nssr | secsr) & XW_FLASH_ERR_FLAGS) != 0) {
    xw_rdp_fail('S', nssr, secsr);  // option byte programming refused
  }

  FLASH->NSCR |= FLASH_NSCR_OBL_LAUNCH;  // reload: regression + mass erase
  for (;;) {
  }
}

void option_bytes_check_oem_keys(void) {
  ensure(((FLASH->NSSR & FLASH_NSSR_OEM1LOCK) == 0) * sectrue, "OEM1 KEY SET");
  ensure(((FLASH->NSSR & FLASH_NSSR_OEM2LOCK) == 0) * sectrue, "OEM2 KEY SET");
}

secbool option_bytes_configure(void) {
  if (sectrue == flash_check_option_bytes()) {
    return sectrue;  // we DID NOT have to change the option bytes
  }

  do {
    flash_set_option_bytes();
  } while (sectrue != flash_check_option_bytes());

  option_bytes_check_oem_keys();

  return secfalse;  // notify that we DID have to change the option bytes
}

#endif  // SECURE_MODE
