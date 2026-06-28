#ifdef dobogusinclude
#include <spi4teensy3.h>
#endif
#include <SPI.h>

#include "hidcustom.h"

int16_t delta[3] = {0, 0, 0};

static bool decodeBootMouseReport(bool is_rpt_id, uint8_t len, const uint8_t *buf, MYMOUSEINFO *out)
{
  if (!buf || !out || len < 3)
    return false;

  uint8_t base = is_rpt_id ? 1 : 0;

  if (base + 2 >= len)
    return false;

  uint8_t buttons = buf[base];

  // Some gaming mice still include a report ID even when the boot parser flag
  // is not set. If byte 0 cannot be a sane mouse button byte, treat it as ID.
  if (!is_rpt_id && (buttons & 0xE0) && len >= 4)
  {
    base = 1;
    buttons = buf[base];
  }

  if (buttons & 0xE0)
    return false;

  out->buttons = buttons & 0x1F;
  out->dX = (int8_t)buf[base + 1];
  out->dY = (int8_t)buf[base + 2];
  out->wheel = (base + 3 < len) ? (int8_t)buf[base + 3] : 0;
  return true;
}

void MouseRptParser::Parse(USBHID *hid, bool is_rpt_id, uint8_t len, uint8_t *buf)
{
  (void)hid;

  MYMOUSEINFO current;
  if (!decodeBootMouseReport(is_rpt_id, len, buf, &current))
    return;

  MYMOUSEINFO *pmi = &current;

  if (CHECK_BIT(prevState.mouseInfo.buttons, MOUSE_LEFT) != CHECK_BIT(pmi->buttons, MOUSE_LEFT))
  {
    if (CHECK_BIT(pmi->buttons, MOUSE_LEFT))
      Mouse.press(MOUSE_LEFT);
    else
      Mouse.release(MOUSE_LEFT);
  }

  if (CHECK_BIT(prevState.mouseInfo.buttons, MOUSE_RIGHT) != CHECK_BIT(pmi->buttons, MOUSE_RIGHT))
  {
    if (CHECK_BIT(pmi->buttons, MOUSE_RIGHT))
      Mouse.press(MOUSE_RIGHT);
    else
      Mouse.release(MOUSE_RIGHT);
  }

  if (CHECK_BIT(prevState.mouseInfo.buttons, MOUSE_MIDDLE) != CHECK_BIT(pmi->buttons, MOUSE_MIDDLE))
  {
    if (CHECK_BIT(pmi->buttons, MOUSE_MIDDLE))
      Mouse.press(MOUSE_MIDDLE);
    else
      Mouse.release(MOUSE_MIDDLE);
  }

  if (CHECK_BIT(prevState.mouseInfo.buttons, MOUSE_PREV) != CHECK_BIT(pmi->buttons, MOUSE_PREV))
  {
    if (CHECK_BIT(pmi->buttons, MOUSE_PREV))
      Mouse.press(MOUSE_PREV);
    else
      Mouse.release(MOUSE_PREV);
  }

  if (CHECK_BIT(prevState.mouseInfo.buttons, MOUSE_NEXT) != CHECK_BIT(pmi->buttons, MOUSE_NEXT))
  {
    if (CHECK_BIT(pmi->buttons, MOUSE_NEXT))
      Mouse.press(MOUSE_NEXT);
    else
      Mouse.release(MOUSE_NEXT);
  }

  if (pmi->dX || pmi->dY)
    OnMouseMove(pmi);

  if (pmi->wheel)
    OnWheelMove(pmi);

  prevState.mouseInfo = current;
}

void MouseRptParser::OnMouseMove(MYMOUSEINFO *mi)
{
  delta[0] += mi->dX;
  delta[1] += mi->dY;
}

void MouseRptParser::OnWheelMove(MYMOUSEINFO *mi)
{
  delta[2] += mi->wheel;
}


#include <usbhub.h>

USB Usb;
USBHub Hub(&Usb);
HIDBoot<USB_HID_PROTOCOL_MOUSE> HidMouse(&Usb);

MouseRptParser Prs;

uint8_t rawhidData[64];
bool usbHostReady = false;
unsigned long lastUsbInitAttempt = 0;

void releaseMouseButtons()
{
  Mouse.release(MOUSE_LEFT);
  Mouse.release(MOUSE_RIGHT);
  Mouse.release(MOUSE_MIDDLE);
  Mouse.release(MOUSE_PREV);
  Mouse.release(MOUSE_NEXT);
}

bool initUsbHost()
{
  lastUsbInitAttempt = millis();

  if (Usb.Init() == -1)
  {
    usbHostReady = false;
    releaseMouseButtons();
    return false;
  }

  HidMouse.SetReportParser(0, &Prs);
  usbHostReady = true;
  return true;
}

void moveChunked(int16_t x, int16_t y, int16_t wheel)
{
  while (x || y || wheel)
  {
    int8_t stepX = (int8_t)constrain(x, -127, 127);
    int8_t stepY = (int8_t)constrain(y, -127, 127);
    int8_t stepWheel = (int8_t)constrain(wheel, -127, 127);

    Mouse.move(stepX, stepY, stepWheel);

    x -= stepX;
    y -= stepY;
    wheel -= stepWheel;
  }
}

void setup()
{
  delay(1200); // Beri waktu PC, mouse fisik, dan MAX3421E Host Shield siap saat cold boot.
  
  // Initialize RawHID and Mouse
  RawHID.begin(rawhidData, sizeof(rawhidData));
  Mouse.begin();
  releaseMouseButtons();

  // Initialize USB Host Shield
  initUsbHost();
}

void loop()
{
  delta[0] = 0;
  delta[1] = 0;
  delta[2] = 0;

  // Process USB Host Shield tasks (read from real physical mouse)
  if (usbHostReady)
  {
    Usb.Task();
  }
  else if (millis() - lastUsbInitAttempt >= 1000)
  {
    initUsbHost();
  }

  // Process RawHID tasks (read commands from Python)
  int bytesRead = RawHID.read();
  if (bytesRead > 0)
  {
    uint8_t cmd = rawhidData[0];
    switch (cmd) {
      case 0x01: // Discovery request
        {
          uint8_t response[64] = {0}; // Initialize to 0
          memcpy(response, "Optical_Mouse", 13);
          RawHID.write(response, 64);
        }
        break;

      case 0x02: // Mouse move
        {
          int16_t x = (int16_t)(rawhidData[1] | (rawhidData[2] << 8));
          int16_t y = (int16_t)(rawhidData[3] | (rawhidData[4] << 8));
          
          // Add movement to real mouse movement
          delta[0] += x;
          delta[1] += y;
        }
        break;

      case 0x03: // Left click down
        Mouse.press(MOUSE_LEFT);
        break;

      case 0x04: // Left click up
        Mouse.release(MOUSE_LEFT);
        break;

      case 0x05: // Mouse wheel
        {
          int8_t wheel = (int8_t)rawhidData[1];
          delta[2] += wheel;
        }
        break;
    }
  }

  // Execute combined movement if any exists
  if (delta[0] != 0 || delta[1] != 0 || delta[2] != 0)
  {
    moveChunked(delta[0], delta[1], delta[2]);
  }
}
