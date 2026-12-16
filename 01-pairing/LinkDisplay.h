#ifndef SL_LINK_DISPLAY_H
#define SL_LINK_DISPLAY_H
/* Call from main only, after drawing normal screen content.
 * allow_probe must be false while armed/running. No electrical hot-swap guarantee. */
void LinkDisplay_Update(int allow_probe);
void LinkDisplay_DrawIdentity(void);
#endif
