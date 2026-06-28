#if !defined(__HIDMOUSERPTPARSER_H__)

#define __HIDMOUSERPTPARSER_H__

#include <usbhid.h>

#define MOUSE_LEFT     1
#define MOUSE_RIGHT   2
#define MOUSE_MIDDLE  4
#define MOUSE_BUTTON4   8
#define MOUSE_BUTTON5   16

void onButtonUp(uint16_t buttonId) __attribute__((weak));
void onButtonDown(uint16_t buttonId) __attribute__((weak));
void onTiltPress(int8_t tiltValue) __attribute__((weak));
void onMouseMove(int8_t xMovement, int8_t yMovement, int8_t scrollValue) __attribute__((weak));


class HIDMouseEvents {
  public:
    virtual void OnButtonDn(uint8_t but_id);
    virtual void OnButtonUp(uint8_t but_id);
    virtual void Move(int8_t xm, int8_t ym, int8_t scr, int8_t tilt);
};

#define RPT_LEN  8

class HIDMouseReportParser : public HIDReportParser {
    HIDMouseEvents *mouEvents;
    uint8_t oldButtons;
    uint8_t xbrute;
    uint8_t ybrute;
    int8_t xm;
    int8_t ym;
    int8_t scr;
    int8_t tilt;

  public:
    HIDMouseReportParser(HIDMouseEvents *evt);
    virtual void Parse(USBHID *hid, bool is_rpt_id, uint8_t len, uint8_t *buf);
};

#endif//__HIDMOUSERPTPARSER_H__
