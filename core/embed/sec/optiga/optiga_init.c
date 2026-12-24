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

#ifdef SECURE_MODE

#include <trezor_bsp.h>
#include <trezor_rtl.h>

#include <sec/optiga.h>
#include <sec/optiga_commands.h>
#include <sec/optiga_init.h>
#include <sec/optiga_transport.h>
#include <sec/secret_keys.h>
#include <sys/systick.h>
#include <sys/bootutils.h>

#include "memzero.h"

optiga_result optiga_init() {
  optiga_transport_power_up();
  return optiga_transport_open_channel();
}

void optiga_deinit() {
  optiga_transport_close_channel();
  optiga_transport_power_down();
}

void optiga_close_channel() { optiga_transport_close_channel(); }

void optiga_power_down() { optiga_transport_power_down(); }

#if defined(OPTIGA_SELF_CHECK) && !defined(OPTIGA_EXPRESS_UNPAIRED)
static optiga_binding_status last_binding = OPTIGA_BINDING_UNTESTED;

optiga_binding_status optiga_last_binding_status(void) { return last_binding; }
#endif

void optiga_init_and_configure(void) {
#if defined(XW1_SHIELDED) && defined(SECMON)
  optiga_transport_clear_session();
  last_binding = OPTIGA_BINDING_UNTESTED;
  if (optiga_init() != OPTIGA_SUCCESS) {
    reboot_to_bootloader();
  }
#ifdef XW1_PAIRING_BUILD
  // Only the exact initial, 64-byte layout may enter legacy PIN unlock.
  // A completed or ambiguous migration always requires the device key.
  static bool bound = false;
  if (!bound) {
    if (optiga_open_application() == OPTIGA_SUCCESS && xw1_factory_binding()) {
      return;
    }
    if (optiga_soft_reset() != OPTIGA_SUCCESS) {
      reboot_to_bootloader();
    }
    optiga_transport_clear_session();
    bound = true;
    xw1_require_channel();
  }
#endif
  uint8_t key[OPTIGA_PAIRING_SECRET_SIZE] = {0};
  bool ok = secret_key_optiga_pairing(key) == sectrue &&
            optiga_sec_chan_handshake(key, sizeof(key)) == OPTIGA_SUCCESS;
  memzero(key, sizeof(key));
  uint8_t sec = 0;
  if (!ok || !optiga_transport_is_shielded() ||
      optiga_open_application() != OPTIGA_SUCCESS || !optiga_read_sec(&sec) ||
      !optiga_transport_is_shielded()) {
    optiga_transport_clear_session();
    reboot_to_bootloader();
  }
  last_binding = OPTIGA_BINDING_VERIFIED;
#else
  optiga_init();

#ifndef OPTIGA_EXPRESS_UNPAIRED
  uint8_t secret[OPTIGA_PAIRING_SECRET_SIZE] = {0};
  secbool secret_ok = secret_key_optiga_pairing(secret);
#ifdef OPTIGA_SELF_CHECK
  last_binding = OPTIGA_BINDING_NO_KEY;
#endif

  if (sectrue == secret_ok) {
    // If the shielded connection cannot be established, reset Optiga and
    // continue without it. In this case, OID_KEY_FIDO and OID_KEY_DEV cannot be
    // used, which means device and FIDO attestation will not work.
    optiga_result handshake = optiga_sec_chan_handshake(secret, sizeof(secret));
#ifdef OPTIGA_SELF_CHECK
    last_binding = handshake == OPTIGA_SUCCESS ? OPTIGA_BINDING_VERIFIED
                                               : OPTIGA_BINDING_FAILED;
#endif
    if (handshake != OPTIGA_SUCCESS) {
      optiga_soft_reset();
    }
  }
  memzero(secret, sizeof(secret));
#else
  // dk2: Trust M Express, pairing secret unknown; a failing handshake would
  // only raise the security event counter (and slow the chip down) each boot.
  (void)secret_key_optiga_pairing;
#endif
  ensure(sectrue * (optiga_open_application() == OPTIGA_SUCCESS),
         "Cannot initialize optiga.");
#endif
}

#endif  // SECURE_MODE

#ifdef KERNEL_MODE

#include <sec/optiga.h>
#include <sec/optiga_commands.h>
#include <sec/optiga_init.h>
#include <sys/irq.h>

#ifdef USE_RTC

#include <sys/rtc.h>
#include <sys/rtc_scheduler.h>

uint32_t rtc_wakeup_event_id = 0;

void optiga_rtc_wakeup_callback(void *context) {
  optiga_power_down();
  rtc_wakeup_event_id = 0;
}

static void optiga_schedule_power_down(uint32_t power_down_time_s) {
  uint32_t current_timestamp;
  rtc_get_timestamp(&current_timestamp);

  if (!rtc_schedule_wakeup_event(current_timestamp + power_down_time_s,
                                 optiga_rtc_wakeup_callback, NULL,
                                 &rtc_wakeup_event_id)) {
    // Failed to schedule RTC event, deinit optiga right away
    optiga_power_down();
  }
}

#endif

void optiga_suspend() {
#ifdef USE_RTC

  uint8_t sec;
  bool status = optiga_read_sec(&sec);

  optiga_close_channel();

  if (status && sec > OPTIGA_SEC_SUSPEND_THR) {
    // Optiga SEC is high, schedule power down after certain time
    // to make sure SEC has enough time to decrease.
    uint32_t power_down_time_s =
        ((sec - OPTIGA_SEC_SUSPEND_THR) * OPTIGA_T_MAX_MS) / 1000;
    optiga_schedule_power_down(power_down_time_s);

  } else {
    optiga_power_down();
  }

#else

  // Without an RTC there is nothing to schedule: close the channel and power
  // the chip down right away. This is what optiga_deinit() does, but that one
  // is secure-only and has no secure-monitor call, while these two do.
  optiga_close_channel();
  optiga_power_down();

#endif  // USE_RTC
}

void optiga_resume() {
#ifdef USE_RTC

  if (rtc_wakeup_event_id != 0) {
    rtc_cancel_wakeup_event(rtc_wakeup_event_id);
    rtc_wakeup_event_id = 0;
    optiga_power_down();
  }

#endif

  optiga_init_and_configure();
}

#endif  // KERNEL_MODE
