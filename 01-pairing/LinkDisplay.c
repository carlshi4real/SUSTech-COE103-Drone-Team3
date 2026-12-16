#include "LinkDisplay.h"
#include "SecureRadio.h"
#include "PairConfig.h"
#include "OLED.h"
#include <stdint.h>
static uint8_t present;
static uint32_t last_probe,last_refresh;
void LinkDisplay_DrawIdentity(void)
{
    /* ASCII avoids adding Chinese glyphs. 21 characters fit at width=6. */
    OLED_ClearArea(0,48,128,16);
    OLED_Printf(0,48,OLED_6X8,"%s C:%s",SL_PAIR_NAME,SL_PAIR_CODE);
    OLED_Printf(0,56,OLED_6X8,"%s FP:%s",SecureRadio_StatusText(),SL_PAIR_FINGERPRINT);
}
void LinkDisplay_Update(int allow_probe)
{
    uint32_t now=SecureRadio_Milliseconds;
    if(allow_probe && (uint32_t)(now-last_probe)>=500u) {
        uint8_t detected;
        last_probe=now;
        detected=OLED_Probe();
        if(detected && !present) OLED_Reconfigure();
        present=detected;
    }
    if(!present || (uint32_t)(now-last_refresh)<200u) return;
    last_refresh=now;
    LinkDisplay_DrawIdentity();
    OLED_Update();
}
