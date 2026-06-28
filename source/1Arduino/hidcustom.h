#include <hidboot.h>
#include <HID-Project.h>

#define CHECK_BIT(var, pos) ((var)&pos)

struct MYMOUSEINFO
{
  uint8_t buttons;
  int8_t dX;
  int8_t dY;
  int8_t wheel;
};

class MouseRptParser : public MouseReportParser
{
  union
  {
    MYMOUSEINFO mouseInfo;
    uint8_t bInfo[sizeof(MYMOUSEINFO)];
  } prevState;

public:
  MouseRptParser() : prevState()
  {
  }

protected:
  void Parse(USBHID *hid, bool is_rpt_id, uint8_t len, uint8_t *buf);

  void OnMouseMove(MYMOUSEINFO *mi);
  void OnWheelMove(MYMOUSEINFO *mi);
};
