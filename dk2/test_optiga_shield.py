"""Compile the real XW1 startup and transport guards against host-only stubs."""
import subprocess
import tempfile
from pathlib import Path

from test_optiga_detail import OPTIGA

STUB = r"""
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <string.h>
#include <assert.h>
#include <setjmp.h>
#include <stdlib.h>
#define XW1_SHIELDED 1
#define SECMON 1
#define OPTIGA_PAIRING_SECRET_SIZE 32
#define OPTIGA_SUCCESS 0
#define OPTIGA_ERR_PROCESS 9
#define OPTIGA_BINDING_UNTESTED 0
#define OPTIGA_BINDING_VERIFIED 1
#define sectrue 1
typedef int optiga_result;
static jmp_buf quit;
static int mode, last_binding, cleared, opened, handshakes, reads;
static bool sec_chan_established;
static void reboot_to_bootloader(void){longjmp(quit,1);}
static void optiga_transport_clear_session(void){sec_chan_established=false;}
static int optiga_init(void){return mode==1;}
static void memzero(void *p,size_t n){cleared++;memset(p,0,n);}
static int secret_key_optiga_pairing(uint8_t *k){memset(k,42,32);return mode!=2;}
static int optiga_sec_chan_handshake(const uint8_t *k,size_t n){
 assert(n==32 && k[0]==42 && !sec_chan_established);
 handshakes++;
 sec_chan_established=mode!=4;
 return mode==3;
}
static bool optiga_transport_is_shielded(void){return sec_chan_established;}
static int optiga_open_application(void){
 assert(sec_chan_established);
 opened++;return mode==5;
}
static bool optiga_read_sec(uint8_t *s){
 assert(sec_chan_established);reads++;
 if(mode==7)sec_chan_established=false;
 return mode!=6;
}
"""
MAIN = r"""
int main(int argc,char **argv){
 mode=atoi(argv[1]);
 sec_chan_established=true;
 if(!setjmp(quit)){
   optiga_init_and_configure();
   assert(mode==0 && sec_chan_established && last_binding==1);
   optiga_init_and_configure();
   assert(handshakes==2 && reads==2 && cleared==2);
 }else{
   assert(mode>0 && last_binding==0 && !sec_chan_established);
   assert(opened==(mode>=5) && reads==(mode>=6) && cleared==(mode>1));
 }
 sec_chan_established=false;
 size_t bytes=16;
 assert(optiga_execute_command(NULL,0,NULL,0,&bytes)==9 && bytes==0);
 return 0;
}
"""


def main() -> None:
    init = (OPTIGA / "optiga_init.c").read_text()
    startup = init[init.index("void optiga_init_and_configure(void)") :].split(
        "#endif  // SECURE_MODE"
    )[0]
    transport = (OPTIGA / "optiga_transport.c").read_text()
    guard = transport[transport.index("optiga_result optiga_execute_command(") :].split(
        "  sec_chan_size = command_size"
    )[0]
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "strict.c"
        source.write_text(STUB + startup + guard + "  abort();\n}\n" + MAIN)
        binary = str(source.with_suffix(""))
        subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", str(source), "-o", binary],
                       check=True)
        for case in range(8):
            subprocess.run([binary, str(case)], check=True)
    print("PASS XW1 strict startup, resume, lost session and error cases")


if __name__ == "__main__":
    main()
