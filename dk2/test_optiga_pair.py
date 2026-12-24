"""Host-only fault injection, compiled from the real XW1 E140 migration."""
import subprocess
import tempfile
from pathlib import Path

from test_optiga_detail import OPTIGA, STUB

FIXTURE = r"""
#define XW1_SHIELDED 1
#define XW1_PIN_F1DB 1
#define XW1_PAIRING_BUILD 1
#define SECMON 1
#include <setjmp.h>
static jmp_buf quit;
static int optiga_last_binding_status(void){return 0;}
static int writes, acl, hardened, bound, required;
static void reboot_to_bootloader(void) { longjmp(quit,1); }
static bool storage_has_pin(void){return mode!=2;}
static void xw1_require_channel(void){required=1;}
static uint8_t option_bytes_rdp_level(void){return mode==3?170:187;}
static bool secret_key_optiga_pairing(uint8_t *k){memset(k,42,32);return mode!=4;}
static int optiga_handshake_diagnostic(const uint8_t *k,size_t n,bool *reply){
 assert(required && !channel);
 calls++;
 if(mode==5)return 5;
 *reply=true;
 if(n==32){
   assert(k[0]==42);
   if(!bound || mode==11)return 8;
 }else{
   assert(n==64 && k[63]==64 && !bound);
   if(mode==7)return 8;
 }
 channel=true;
 return 0;
}
static void memzero(void *p,size_t n){memset(p,0,n);}
static void optiga_transport_clear_session(void){channel=false;}
static int optiga_soft_reset(void){resets++;return 0;}
static int optiga_open_application(void){return 0;}
static bool read_metadata(uint16_t oid,optiga_metadata *m){
 metas++;
 static uint8_t state,src[]={225,252,7,254,32,225,64},type=34,size=64,used,ex=0,nev=255;
 state=mode==12?7:1;
 used=bound?32:64;
 if(mode==13)used=31;
 m->lcso=(optiga_metadata_item){&state,1};
 m->change=(optiga_metadata_item){hardened?src+4:src,hardened?3:7};
 m->read=(optiga_metadata_item){hardened?&nev:src,hardened?1:3};
 if(mode==14)m->read.len=2;
 if(mode==15 && hardened)m->read=(optiga_metadata_item){src,3};
 if(mode==16)m->meta_update=m->read;
 m->execute=(optiga_metadata_item){&ex,1};
 m->data_type=(optiga_metadata_item){&type,1};
 m->max_size=(optiga_metadata_item){&size,1};
 m->used_size=(optiga_metadata_item){&used,1};
 return true;
}
static int optiga_set_data_object(uint16_t oid,bool meta,const uint8_t *p,size_t n){
 assert(required && channel && !bound && oid==0xe140);
 if(meta){
   const uint8_t wanted[]={32,8,208,3,32,225,64,209,1,255};
   assert(!hardened && n==sizeof(wanted) && !memcmp(p,wanted,n));
   acl++;
   if(mode==8)return 2;
   hardened=1;
 }else{
   assert(hardened && n==32 && p[0]==42 && !writes);
   writes++;
   if(mode==10)return 2;
   bound=1;
   if(mode==18)return 2;
 }
 return 0;
}
"""
MAIN = r"""
int main(int argc,char **argv){
 mode=atoi(argv[1]);
 hardened=mode==17;
 uint32_t status=optiga_self_check(0);
 assert(!calls && !writes && !acl);
 if(mode==1){assert(!status&&!optiga_self_check(OPTIGA_CHECK_BIND));return 0;}
 if(setjmp(quit)){
   assert(!channel && mode!=0 && mode!=17);
   assert(writes==(mode==10||mode==11||mode==18));
   assert(acl==(mode==8||mode==10||mode==11||mode==15||mode==18));
 }else{
   assert(optiga_self_check(OPTIGA_CHECK_BIND));
   assert(mode==0||mode==17);
   assert(writes==1 && bound && hardened && channel && calls==3);
   assert(acl==(mode==0));
   assert(!optiga_self_check(OPTIGA_CHECK_BIND));
   status=optiga_self_check(0);
   assert((status>>20)==6 && writes==1);
 }
 return 0;
}
"""


def main() -> None:
    src = (OPTIGA / "optiga.c").read_text()
    header = (OPTIGA / "inc/sec/optiga.h").read_text()
    ops = header[header.index("enum {\n  OPTIGA_CHECK_STATUS") :].split("};")[0] + "};"
    routine = src[src.index("#ifdef OPTIGA_SELF_CHECK") : src.index("static bool write_metadata")]
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "bind.c"
        source.write_text(STUB.split("static bool read_metadata")[0] + FIXTURE + ops
                          + "\n" + routine + MAIN)
        binary = str(source.with_suffix(""))
        subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", str(source), "-o", binary],
                       check=True)
        for case in range(19):
            subprocess.run([binary, str(case)], check=True)
    print("PASS XW1 migration and fault cases (19)")


if __name__ == "__main__":
    main()
