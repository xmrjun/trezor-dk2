"""Compile the actual diagnostic routine against a host-only OPTIGA stub."""

import subprocess
import tempfile
from pathlib import Path

OPTIGA = Path(__file__).resolve().parents[1] / "core/embed/sec/optiga"
STUB = r"""
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <assert.h>
#include <stdlib.h>
#define OPTIGA_SELF_CHECK 1
#define OPTIGA_PAIRING_SECRET_SIZE 32
#define sectrue 1
typedef int optiga_result;
enum { OPTIGA_SUCCESS=0, OPTIGA_ERR_UNEXPECTED=8,
       OPTIGA_OID_PTFBIND_SECRET=0xe140, OPTIGA_OID_CERT=0xe0e0,
       OPTIGA_OID_ECC_KEY=0xe0f0, OPTIGA_ACCESS_COND_NEV=255,
       OPTIGA_ACCESS_COND_ALW=0, OPTIGA_ACCESS_COND_CONF=32,
       OPTIGA_DATA_TYPE_PTFBIND=0x22, OPTIGA_LCS_CR=1, OPTIGA_LCS_IN=3,
       OPTIGA_LCS_OP=7, OPTIGA_LCS_TE=15 };
typedef struct {const uint8_t *ptr; uint16_t len;} optiga_metadata_item;
typedef struct {optiga_metadata_item lcso,change,data_type,used_size,max_size,read,execute,meta_update;} optiga_metadata;
static int mode,calls,resets,reads,metas;
static bool channel;
static bool storage_is_unlocked(void){return mode!=1;}
static bool optiga_transport_is_shielded(void){return channel;}
static bool optiga_read_sec(uint8_t *v){
  reads++; *v=mode==9?20:0;
  return !(mode==6 && channel);
}
static bool read_metadata(uint16_t oid,optiga_metadata *m){
  const uint16_t ids[]={0xe140,0xe0e1,0xe0e2,0xe0f0,0xe0f2};
  assert(oid==ids[(metas++)%5]);
  static uint8_t state=1,change[]={32,225,64},type=34,size[]={0,64},used=64;
  if(mode==10 && oid==0xe140)return false;
  m->lcso=(optiga_metadata_item){&state,1};
  m->change=(optiga_metadata_item){change,3};
  m->data_type=(optiga_metadata_item){&type,1};
  m->max_size=(optiga_metadata_item){size,2};
  if(mode==11)used=32;
  if(mode!=12)m->used_size=(optiga_metadata_item){&used,1};
  return true;
}
#ifdef OPTIGA_EXPRESS_UNPAIRED
static uint8_t option_bytes_rdp_level(void){return 187;}
static bool secret_key_optiga_pairing(uint8_t *k){memset(k,42,32);return mode!=2;}
static int optiga_handshake_diagnostic(const uint8_t *k,size_t n,bool *reply){
  assert(!channel);calls++;
  assert((calls==1 && n==32 && k[0]==42)||(calls==2 && n==64 && k[63]==64));
  if(mode==4)return 5;
  if(mode==13)return 8;
  *reply=true;
  if(mode==14 || ((mode==3||mode==11||mode==12) && calls==1))return 8;
  channel=true;return 0;
}
static void memzero(void *p,size_t n){memset(p,0,n);}
static void optiga_transport_clear_session(void){channel=false;}
static int optiga_soft_reset(void){resets++;return mode==8&&resets==2?2:0;}
static int optiga_open_application(void){return mode==5 && channel?1:0;}
#else
static int optiga_last_binding_status(void){return 1;}
#endif
"""
TEST = r"""
int main(int argc,char **argv){
  assert(argc==2);mode=atoi(argv[1]);
  uint32_t status=optiga_self_check(0);
  assert(!calls&&!resets&&!channel);
  assert(!optiga_self_check(255));
  uint32_t next=optiga_self_check(1);
  int bus=reads+metas;
  uint32_t meta=optiga_self_check(2),r=optiga_self_check(3);
  assert(bus==reads+metas);
#ifdef OPTIGA_EXPRESS_UNPAIRED
  if(mode==1){assert(!status&&!next&&!r&&!meta&&!bus);return 0;}
  if(mode==9||mode==10){assert(!(status&CHECK_CAN_PROBE)&&!calls&&!resets);return 0;}
  assert(optiga_self_check(4)==0x200301bb);
  assert(optiga_self_check(5)==0x40e1);
  assert(optiga_self_check(16)==0);
  assert((meta>>27)==3&&((meta>>9)&511)==(mode==11?33:65));
  assert(status&CHECK_CAN_PROBE);
  if(mode==8){assert(next==CHECK_RESTART&&optiga_self_check(1)==next);return 0;}
  const int expected[]={1,0,2,7,21,5,6,1,0,0,0,7,7,24,7};
  assert((r&255)==expected[mode]);
  int extra=mode==3||mode==12||mode==14;
  assert(((r>>8)&255)==(mode==14?7:extra));
  assert(calls==(mode==2?0:1+extra));
  assert(resets==(mode==2?0:calls+1));
  assert(!channel&&(next&CHECK_PLAIN));
  assert(((next>>22)&7)==(mode==2?3:expected[mode]==1?1:2));
  int n=calls;
  assert(optiga_self_check(1)==next&&calls==n);
#else
  assert(status==next&&meta==0&&r==0&&calls==0&&resets==0);
#endif
}
"""


def main() -> None:
    src = (OPTIGA / "optiga.c").read_text()
    header = (OPTIGA / "inc/sec/optiga.h").read_text()
    ops = header[header.index("enum {\n  OPTIGA_CHECK_STATUS") :].split("};")[0] + "};"
    routine = src[src.index("#ifdef OPTIGA_SELF_CHECK") : src.index("static bool write_metadata")]
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "probe.c"
        source.write_text(STUB + ops + "\n" + routine + TEST)
        binary = str(source.with_suffix(""))
        for xw1 in (True, False):
            flags = ["-DOPTIGA_EXPRESS_UNPAIRED"] if xw1 else []
            subprocess.run(
                ["cc", "-std=c11", "-Wall", "-Werror", *flags, str(source), "-o", binary],
                check=True,
            )
            for case in range(15 if xw1 else 1):
                subprocess.run([binary, str(case)], check=True)
    print("PASS 15 xw1 scenarios and DK2 regression")


if __name__ == "__main__":
    main()
