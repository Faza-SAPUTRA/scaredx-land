#include <HID-Project.h>
#include <HID-Settings.h>
#include <SPI.h>
#include <hiduniversal.h>
#include <usbhub.h>

#include "universal_mouse_parser.h"

namespace {
USB Usb;
USBHub Hub(&Usb);
HIDUniversal Hid(&Usb);
UniversalMouseEvents MouseEvents;
UniversalMouseParser MouseParser(&MouseEvents);

uint8_t rawhidData[64];
bool usbHostReady = false;
unsigned long lastUsbInitAttempt = 0;

int16_t aimScalePermille = 1000;
int16_t passthroughScalePermille = 1000;

void moveChunked(int16_t x, int16_t y, int16_t wheel) {
  while (x || y || wheel) {
    int8_t stepX = (int8_t)constrain(x, -127, 127);
    int8_t stepY = (int8_t)constrain(y, -127, 127);
    int8_t stepWheel = (int8_t)constrain(wheel, -127, 127);

    Mouse.move(stepX, stepY, stepWheel);

    x -= stepX;
    y -= stepY;
    wheel -= stepWheel;
  }
}


void releaseMouseButtons() {
  Mouse.release(MOUSE_LEFT);
  Mouse.release(MOUSE_RIGHT);
  Mouse.release(MOUSE_MIDDLE);
  Mouse.release(MOUSE_PREV);
  Mouse.release(MOUSE_NEXT);
}

bool initUsbHost() {
  lastUsbInitAttempt = millis();

  if (Usb.Init() == -1) {
    usbHostReady = false;
    releaseMouseButtons();
    return false;
  }

  Hid.SetReportParser(0, &MouseParser);
  usbHostReady = true;
  return true;
}

void handleRawHID() {
  if (RawHID.read() <= 0) {
    return;
  }

  uint8_t cmd = rawhidData[0];
  switch (cmd) {
    case 0x01: {
      uint8_t response[64] = {0};
      memcpy(response, "Optical_Mouse", 13);
      response[32] = MouseParser.activeLayout();
      response[33] = MouseParser.lastReportLength();
      RawHID.write(response, sizeof(response));
      break;
    }

    case 0x02: {
      int16_t x = (int16_t)(rawhidData[1] | (rawhidData[2] << 8));
      int16_t y = (int16_t)(rawhidData[3] | (rawhidData[4] << 8));
      moveChunked(
        (int16_t)(((int32_t)x * aimScalePermille) / 1000),
        (int16_t)(((int32_t)y * aimScalePermille) / 1000),
        0
      );
      break;
    }

    case 0x03:
      Mouse.press(MOUSE_LEFT);
      break;

    case 0x04:
      Mouse.release(MOUSE_LEFT);
      break;

    case 0x05:
      moveChunked(0, 0, (int8_t)rawhidData[1]);
      break;

    case 0x06:
      aimScalePermille = constrain(
        (int16_t)(rawhidData[1] | (rawhidData[2] << 8)),
        100,
        4000
      );
      break;

    case 0x07:
      passthroughScalePermille = constrain(
        (int16_t)(rawhidData[1] | (rawhidData[2] << 8)),
        100,
        4000
      );
      MouseEvents.setScalePermille(passthroughScalePermille);
      break;

    case 0x08:
      releaseMouseButtons();
      break;

    case 0x09: {
      uint8_t response[64] = {0};
      memcpy(response, "Mouse_Report", 12);
      response[16] = MouseParser.activeLayout();
      response[17] = MouseParser.lastReportLength();
      MouseParser.copyLastReport(response + 24, 16);
      RawHID.write(response, sizeof(response));
      break;
    }
  }
}
}

void setup() {
  delay(1200);
  RawHID.begin(rawhidData, sizeof(rawhidData));
  Mouse.begin();
  releaseMouseButtons();
  MouseEvents.setScalePermille(passthroughScalePermille);
  initUsbHost();
}

void loop() {
  if (usbHostReady) {
    Usb.Task();
  } else if (millis() - lastUsbInitAttempt >= 1000) {
    initUsbHost();
  }

  handleRawHID();
}
