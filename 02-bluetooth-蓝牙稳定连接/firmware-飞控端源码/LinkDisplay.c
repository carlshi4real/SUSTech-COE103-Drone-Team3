#include "LinkDisplay.h"
#include "SecureRadio.h"
#include "PhoneController.h"
#include "PairConfig.h"
#include "OLED.h"
#include <stdint.h>
static uint8_t present;
static uint32_t last_probe,last_refresh;
void LinkDisplay_DrawIdentity(void)
{
    /* ASCII avoids adding Chinese glyphs. 21 characters fit at width=6. */
    OLED_ClearArea(0,48,128,16);
    const char *owner = (PhoneController_Flags() & 1u) ? "PHONE" : "RC";
    OLED_Printf(0,48,OLED_6X8,"%s CTRL:%s",SL_PAIR_CODE,owner);
    OLED_Printf(0,56,OLED_6X8,"RC:%s PH:%s",SecureRadio_StatusText(),PhoneController_Status());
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
