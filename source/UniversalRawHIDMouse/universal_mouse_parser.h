#ifndef UNIVERSAL_MOUSE_PARSER_H
#define UNIVERSAL_MOUSE_PARSER_H

#include <Arduino.h>
#include <HID-Project.h>
#include <usbhid.h>

class UniversalMouseEvents {
public:
  UniversalMouseEvents();
  void setScalePermille(int16_t scale);
  void buttons(uint8_t buttons);
  void move(int16_t x, int16_t y, int16_t wheel, int16_t tilt);

private:
  uint8_t oldButtons;
  int16_t scalePermille;

  void updateButton(uint8_t mask, uint8_t mouseButton, uint8_t buttons);
  int8_t scaleStep(int16_t value) const;
};

class UniversalMouseParser : public HIDReportParser {
public:
  explicit UniversalMouseParser(UniversalMouseEvents *events);
  void Parse(USBHID *hid, bool is_rpt_id, uint8_t len, uint8_t *buf) override;
  uint8_t activeLayout() const;
  uint8_t lastReportLength() const;
  uint8_t copyLastReport(uint8_t *dst, uint8_t maxLen) const;

private:
  enum Layout : uint8_t {
    LAYOUT_BOOT_8 = 1,
    LAYOUT_REPORT_BOOT_8 = 2,
    LAYOUT_16_BIT = 3,
    LAYOUT_REPORT_16_BIT = 4,
    LAYOUT_PADDED_16_BIT = 5,
    LAYOUT_REPORT_PADDED_16_BIT = 6,
    LAYOUT_WHEEL_BOOT_8 = 7,
    LAYOUT_REPORT_WHEEL_BOOT_8 = 8,
    LAYOUT_BUTTONS16_BOOT_8 = 9,
    LAYOUT_REPORT_BUTTONS16_BOOT_8 = 10
  };

  struct DecodedReport {
    uint8_t buttons;
    int16_t x;
    int16_t y;
    int16_t wheel;
    int16_t tilt;
    uint8_t score;
    Layout layout;
  };

  UniversalMouseEvents *mouseEvents;
  Layout learnedLayout;
  uint8_t learnedReportId;
  bool hasLearnedReportId;
  uint8_t learnedConfidence;
  uint8_t lastLen;
  uint8_t lastReport[16];

  bool decode(uint8_t len, const uint8_t *buf, Layout layout, DecodedReport *out) const;
  DecodedReport chooseReport(uint8_t len, const uint8_t *buf, bool isReportId);
  bool layoutHasReportId(Layout layout) const;
  bool looksLikeReferencePadded(uint8_t len, const uint8_t *buf, bool reportId) const;
  bool looksLikePaddedMotion(uint8_t len, const uint8_t *buf, uint8_t base) const;
  int8_t readS8(uint8_t len, const uint8_t *buf, uint8_t index) const;
  int16_t readS16LE(uint8_t len, const uint8_t *buf, uint8_t index) const;
  bool looksLikeS16Pair(uint8_t len, const uint8_t *buf, uint8_t lowIndex, uint8_t highIndex) const;
};

#endif
