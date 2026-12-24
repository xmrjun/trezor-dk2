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

#if USE_OPTIGA

#include "py/objstr.h"

#include <trezor_bsp.h>
#include <sec/optiga.h>
#include <sec/optiga_commands.h>

/// package: trezorcrypto.optiga

/// class OptigaError(Exception):
///     """Error returned by the Optiga chip."""
MP_DEFINE_EXCEPTION(OptigaError, Exception)
/// class SigningInaccessible(OptigaError):
///     """The signing key is inaccessible.
///     Typically, this will happen after the bootloader has been unlocked.
///     """
MP_DEFINE_EXCEPTION(SigningInaccessible, OptigaError)

/// mock:global
/// def get_certificate(cert_index: int) -> bytes:
///     """
///     Return the certificate stored at the given index.
///     """
static mp_obj_t mod_trezorcrypto_optiga_get_certificate(mp_obj_t cert_index) {
  mp_int_t idx = mp_obj_get_int(cert_index);
  if (idx < 0 || idx >= OPTIGA_CERT_COUNT) {
    mp_raise_ValueError(MP_ERROR_TEXT("Invalid index."));
  }

  size_t cert_size = 0;
  if (!optiga_cert_size(idx, &cert_size)) {
    mp_raise_msg(&mp_type_OptigaError,
                 MP_ERROR_TEXT("Failed to get certificate size."));
  }

  vstr_t cert = {0};
  vstr_init_len(&cert, cert_size);
  if (!optiga_read_cert(idx, (uint8_t *)cert.buf, cert.alloc, &cert_size)) {
    vstr_clear(&cert);
    mp_raise_msg(&mp_type_OptigaError,
                 MP_ERROR_TEXT("Failed to read certificate."));
  }

  cert.len = cert_size;
  return mp_obj_new_bytes_from_vstr(&cert);
}
static MP_DEFINE_CONST_FUN_OBJ_1(mod_trezorcrypto_optiga_get_certificate_obj,
                                 mod_trezorcrypto_optiga_get_certificate);

/// def sign(
///     key_index: int,
///     digest: AnyBytes,
/// ) -> bytes:
///     """
///     Uses the private key at key_index to produce a DER-encoded signature of
///     the digest.
///     """
static mp_obj_t mod_trezorcrypto_optiga_sign(mp_obj_t key_index,
                                             mp_obj_t digest) {
  mp_int_t idx = mp_obj_get_int(key_index);
  if (idx < 0 || idx >= OPTIGA_ECC_KEY_COUNT) {
    mp_raise_ValueError(MP_ERROR_TEXT("Invalid index."));
  }

  mp_buffer_info_t dig = {0};
  mp_get_buffer_raise(digest, &dig, MP_BUFFER_READ);
  if (dig.len != 32) {
    mp_raise_ValueError(MP_ERROR_TEXT("Invalid length of digest."));
  }

  vstr_t sig = {0};
  vstr_init_len(&sig, MAX_DER_SIGNATURE_SIZE);
  size_t sig_size = 0;
  optiga_sign_result ret =
      optiga_sign(idx, (const uint8_t *)dig.buf, dig.len, ((uint8_t *)sig.buf),
                  sig.alloc, &sig_size);
  if (ret != OPTIGA_SIGN_SUCCESS) {
    vstr_clear(&sig);
    if (ret == OPTIGA_SIGN_INACCESSIBLE) {
      mp_raise_msg(&mp_type_SigningInaccessible,
                   MP_ERROR_TEXT("Signing inaccessible."));
    } else {
      mp_raise_msg(&mp_type_OptigaError, MP_ERROR_TEXT("Signing failed."));
    }
  }

  sig.len = sig_size;
  return mp_obj_new_bytes_from_vstr(&sig);
}
static MP_DEFINE_CONST_FUN_OBJ_2(mod_trezorcrypto_optiga_sign_obj,
                                 mod_trezorcrypto_optiga_sign);

#ifdef OPTIGA_SELF_CHECK
#ifdef XW1_PAIRING_BUILD
/// def bind_device() -> bool:
///     """XW1 migration only. Takes no host data."""
static mp_obj_t mod_trezorcrypto_optiga_bind_device(void) {
  return mp_obj_new_bool(optiga_self_check(OPTIGA_CHECK_BIND) == 1);
}
static MP_DEFINE_CONST_FUN_OBJ_0(mod_trezorcrypto_optiga_bind_device_obj,
                                 mod_trezorcrypto_optiga_bind_device);
#endif

/// def self_check(verify_pairing: bool) -> tuple[int, int, int, bytes]:
///     """Return DK2 or xw1 diagnostic flags. Never returns object data."""
static mp_obj_t mod_trezorcrypto_optiga_self_check(mp_obj_t verify) {
  uint32_t status = optiga_self_check(
      verify == mp_const_true ? OPTIGA_CHECK_PROBE : OPTIGA_CHECK_STATUS);
  uint32_t rules[OPTIGA_CHECK_RULE_WORDS] = {0};
  if (status != 0) {
    for (size_t i = 0; i < MP_ARRAY_SIZE(rules); ++i) {
      rules[i] = optiga_self_check(OPTIGA_CHECK_RULES + i);
    }
  }
  mp_obj_t fields[] = {
      mp_obj_new_int_from_uint(status),
      mp_obj_new_int_from_uint(optiga_self_check(OPTIGA_CHECK_METADATA)),
      mp_obj_new_int_from_uint(optiga_self_check(OPTIGA_CHECK_RESULTS)),
      mp_obj_new_bytes((const uint8_t *)rules, sizeof(rules)),
  };
  return mp_obj_new_tuple(MP_ARRAY_SIZE(fields), fields);
}
static MP_DEFINE_CONST_FUN_OBJ_1(mod_trezorcrypto_optiga_self_check_obj,
                                 mod_trezorcrypto_optiga_self_check);
#endif

/// def get_sec() -> int | None:
///     """
///     Returns the value of Optiga's security event counter.
///     """
static mp_obj_t mod_trezorcrypto_optiga_get_sec() {
  uint8_t sec = 0;
  if (optiga_read_sec(&sec)) {
    return mp_obj_new_int_from_uint(sec);
  }
  return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_0(mod_trezorcrypto_optiga_get_sec_obj,
                                 mod_trezorcrypto_optiga_get_sec);

#if USE_OPTIGA_TESTING
/// def set_sec_max() -> None:
///     """
///     Set Optiga's security event counter to maximum.
///     """
static mp_obj_t mod_trezorcrypto_optiga_set_sec_max() {
  optiga_set_sec_max();
  return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_0(mod_trezorcrypto_optiga_set_sec_max_obj,
                                 mod_trezorcrypto_optiga_set_sec_max);
#endif

/// DEVICE_CERT_INDEX: int
/// DEVICE_ECC_KEY_INDEX: int

static const mp_rom_map_elem_t mod_trezorcrypto_optiga_globals_table[] = {
    {MP_ROM_QSTR(MP_QSTR___name__), MP_ROM_QSTR(MP_QSTR_optiga)},
    {MP_ROM_QSTR(MP_QSTR_get_certificate),
     MP_ROM_PTR(&mod_trezorcrypto_optiga_get_certificate_obj)},
    {MP_ROM_QSTR(MP_QSTR_sign), MP_ROM_PTR(&mod_trezorcrypto_optiga_sign_obj)},
#ifdef OPTIGA_SELF_CHECK
#ifdef XW1_PAIRING_BUILD
    {MP_ROM_QSTR(MP_QSTR_bind_device),
     MP_ROM_PTR(&mod_trezorcrypto_optiga_bind_device_obj)},
#endif
    {MP_ROM_QSTR(MP_QSTR_self_check),
     MP_ROM_PTR(&mod_trezorcrypto_optiga_self_check_obj)},
#endif
    {MP_ROM_QSTR(MP_QSTR_get_sec),
     MP_ROM_PTR(&mod_trezorcrypto_optiga_get_sec_obj)},
#if USE_OPTIGA_TESTING
    {MP_ROM_QSTR(MP_QSTR_set_sec_max),
     MP_ROM_PTR(&mod_trezorcrypto_optiga_set_sec_max_obj)},
#endif
    {MP_ROM_QSTR(MP_QSTR_DEVICE_CERT_INDEX),
     MP_ROM_INT(OPTIGA_DEVICE_CERT_INDEX)},
    {MP_ROM_QSTR(MP_QSTR_DEVICE_ECC_KEY_INDEX),
     MP_ROM_INT(OPTIGA_DEVICE_ECC_KEY_INDEX)},
    {MP_ROM_QSTR(MP_QSTR_OptigaError), MP_ROM_PTR(&mp_type_OptigaError)},
    {MP_ROM_QSTR(MP_QSTR_SigningInaccessible),
     MP_ROM_PTR(&mp_type_SigningInaccessible)}};
static MP_DEFINE_CONST_DICT(mod_trezorcrypto_optiga_globals,
                            mod_trezorcrypto_optiga_globals_table);

static const mp_obj_module_t mod_trezorcrypto_optiga_module = {
    .base = {&mp_type_module},
    .globals = (mp_obj_dict_t *)&mod_trezorcrypto_optiga_globals,
};

#endif
