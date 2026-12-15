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

// Power manager backend for boards permanently powered from USB without a
// battery or PMIC (STM32U5G9J-DK2). It always reports external power and a
// full battery; the board cannot switch itself off.

#include <trezor_bsp.h>
#include <trezor_rtl.h>

#include <io/power_manager.h>

#include "../power_manager_poll.h"

#ifdef FIXED_PM_NPM1300_I2C_INSTANCE
#include <sys/i2c_bus.h>
#endif

#ifdef KERNEL_MODE

#ifdef FIXED_PM_NPM1300_I2C_INSTANCE
// Raises the nPM1300 VBUS input current limit from its 100 mA power-up default
// to 500 mA (the same values as the full npm1300 driver). Charging and every
// other PMIC setting stay at their defaults.
static void npm1300_raise_vbus_limit(void) {
  // NPM1300_VBUSINILIM0, NPM1300_VBUSINILIMSTARTUP = 500 mA, then
  // NPM1300_TASKUPDATEILIMSW = SELVBUSILIM0 to apply it
  static const uint8_t regs[][3] = {
      {0x02, 0x01, 5},
      {0x02, 0x02, 5},
      {0x02, 0x00, 1},
  };

  i2c_bus_t* bus = i2c_bus_open(FIXED_PM_NPM1300_I2C_INSTANCE);
  if (bus == NULL) {
    return;
  }

  for (size_t i = 0; i < ARRAY_LENGTH(regs); i++) {
    i2c_op_t ops[] = {
        {
            .flags = I2C_FLAG_TX | I2C_FLAG_EMBED,
            .size = 3,
            .data = {regs[i][0], regs[i][1], regs[i][2]},
        },
    };
    i2c_packet_t pkt = {
        .address = 0x6B,
        .timeout = 10,
        .op_count = ARRAY_LENGTH(ops),
        .ops = ops,
    };
    i2c_bus_submit_and_wait(bus, &pkt);
  }

  i2c_bus_close(bus);
}
#endif

pm_status_t pm_init(bool inherit_state) {
#ifdef FIXED_PM_NPM1300_I2C_INSTANCE
  npm1300_raise_vbus_limit();
#endif
  if (!pm_poll_init()) {
    return PM_ERROR;
  }
  return PM_OK;
}

void pm_deinit(void) { pm_poll_deinit(); }

pm_status_t pm_hibernate(void) { return PM_ERROR; }

pm_status_t pm_suspend(wakeup_flags_t* wakeup_reason) {
  return PM_ERROR;
}

pm_status_t pm_turn_on(void) { return PM_OK; }
pm_status_t pm_charging_enable(void) { return PM_OK; }
pm_status_t pm_charging_disable(void) { return PM_OK; }

pm_status_t pm_get_state(pm_state_t* state) {
  memset(state, 0, sizeof(*state));
  state->usb_connected = true;
  state->battery_connected = false;
  state->ntc_connected = false;
  state->charging_status = PM_BATTERY_IDLE;
  state->power_status = PM_STATE_ACTIVE;
  state->soc = 100;
  return PM_OK;
}

bool pm_is_charging(void) { return false; }

bool pm_usb_is_connected(void) { return true; }

pm_status_t pm_set_soc_target(uint8_t target) { return PM_OK; }

#endif  // KERNEL_MODE
