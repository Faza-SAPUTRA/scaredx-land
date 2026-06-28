#include "universal_mouse_parser.h"

UniversalMouseEvents::UniversalMouseEvents()
  : oldButtons(0),
    scalePermille(1000) {
}

void UniversalMouseEvents::setScalePermille(int16_t scale) {
  scalePermille = constrain(scale, 100, 4000);
}

void UniversalMouseEvents::updateButton(uint8_t mask, uint8_t mouseButton, uint8_t buttons) {
  bool wasDown = (oldButtons & mask) != 0;
  bool isDown = (buttons & mask) != 0;

  if (wasDown == isDown) {
    return;
  }

  if (isDown) {
    Mouse.press(mouseButton);
  } else {
    Mouse.release(mouseButton);
  }
}

void UniversalMouseEvents::buttons(uint8_t buttons) {
  updateButton(0x01, MOUSE_LEFT, buttons);
  updateButton(0x02, MOUSE_RIGHT, buttons);
  updateButton(0x04, MOUSE_MIDDLE, buttons);
  updateButton(0x08, MOUSE_PREV, buttons);
  updateButton(0x10, MOUSE_NEXT, buttons);
  oldButtons = buttons;
}

int8_t UniversalMouseEvents::scaleStep(int16_t value) const {
  int32_t scaled = ((int32_t)value * scalePermille) / 1000;
  return (int8_t)constrain(scaled, -127, 127);
}

void UniversalMouseEvents::move(int16_t x, int16_t y, int16_t wheel, int16_t tilt) {
  (void)tilt;

  while (x || y || wheel) {
    int16_t rawX = constrain(x, -127, 127);
    int16_t rawY = constrain(y, -127, 127);
    int16_t rawWheel = constrain(wheel, -127, 127);
    int8_t stepX = scaleStep(rawX);
    int8_t stepY = scaleStep(rawY);
    int8_t stepWheel = scaleStep(rawWheel);

    if (stepX == 0 && rawX != 0) {
      stepX = rawX > 0 ? 1 : -1;
    }
    if (stepY == 0 && rawY != 0) {
      stepY = rawY > 0 ? 1 : -1;
    }
    if (stepWheel == 0 && rawWheel != 0) {
      stepWheel = rawWheel > 0 ? 1 : -1;
    }

    Mouse.move(stepX, stepY, stepWheel);

    x -= rawX;
    y -= rawY;
    wheel -= rawWheel;
  }
}

UniversalMouseParser::UniversalMouseParser(UniversalMouseEvents *events)
  : mouseEvents(events),
    learnedLayout(LAYOUT_PADDED_16_BIT),
    learnedReportId(0),
    hasLearnedReportId(false),
    learnedConfidence(0),
    lastLen(0),
    lastReport() {
}

uint8_t UniversalMouseParser::activeLayout() const {
  return (uint8_t)learnedLayout;
}

uint8_t UniversalMouseParser::lastReportLength() const {
  return lastLen;
}

uint8_t UniversalMouseParser::copyLastReport(uint8_t *dst, uint8_t maxLen) const {
  if (!dst || maxLen == 0) {
    return 0;
  }

  uint8_t count = min(lastLen, (uint8_t)sizeof(lastReport));
  count = min(count, maxLen);
  memcpy(dst, lastReport, count);
  return count;
}

int8_t UniversalMouseParser::readS8(uint8_t len, const uint8_t *buf, uint8_t index) const {
  if (index >= len) {
    return 0;
  }
  return (int8_t)buf[index];
}

int16_t UniversalMouseParser::readS16LE(uint8_t len, const uint8_t *buf, uint8_t index) const {
  if ((uint16_t)index + 1 >= len) {
    return 0;
  }
  uint16_t value = (uint16_t)buf[index] | ((uint16_t)buf[index + 1] << 8);
  return (int16_t)value;
}

bool UniversalMouseParser::looksLikeS16Pair(uint8_t len, const uint8_t *buf, uint8_t lowIndex, uint8_t highIndex) const {
  if (lowIndex >= len || highIndex >= len) {
    return false;
  }

  uint8_t low = buf[lowIndex];
  uint8_t high = buf[highIndex];
  return (high == 0x00 && low <= 0x7F) || (high == 0xFF && low >= 0x80);
}

bool UniversalMouseParser::decode(uint8_t len, const uint8_t *buf, Layout layout, DecodedReport *out) const {
  if (!out) {
    return false;
  }

  DecodedReport r = {0, 0, 0, 0, 0, 0, layout};

  switch (layout) {
    case LAYOUT_BOOT_8:
      if (len < 3) {
        return false;
      }
      r.buttons = buf[0];
      r.x = readS8(len, buf, 1);
      r.y = readS8(len, buf, 2);
      r.wheel = readS8(len, buf, 3);
      r.tilt = readS8(len, buf, 4);
      break;

    case LAYOUT_REPORT_BOOT_8:
      if (len < 4) {
        return false;
      }
      r.buttons = buf[1];
      r.x = readS8(len, buf, 2);
      r.y = readS8(len, buf, 3);
      r.wheel = readS8(len, buf, 4);
      r.tilt = readS8(len, buf, 5);
      break;

    case LAYOUT_16_BIT:
      if (len < 5) {
        return false;
      }
      if (!looksLikeS16Pair(len, buf, 1, 2) || !looksLikeS16Pair(len, buf, 3, 4)) {
        return false;
      }
      r.buttons = buf[0];
      r.x = readS16LE(len, buf, 1);
      r.y = readS16LE(len, buf, 3);
      r.wheel = readS8(len, buf, 5);
      r.tilt = readS8(len, buf, 6);
      break;

    case LAYOUT_REPORT_16_BIT:
      if (len < 6) {
        return false;
      }
      if (!looksLikeS16Pair(len, buf, 2, 3) || !looksLikeS16Pair(len, buf, 4, 5)) {
        return false;
      }
      r.buttons = buf[1];
      r.x = readS16LE(len, buf, 2);
      r.y = readS16LE(len, buf, 4);
      r.wheel = readS8(len, buf, 6);
      r.tilt = readS8(len, buf, 7);
      break;

    case LAYOUT_PADDED_16_BIT:
      if (len < 5) {
        return false;
      }
      r.buttons = buf[0];
      r.x = readS8(len, buf, 2);
      r.y = readS8(len, buf, 4);
      r.wheel = readS8(len, buf, 6);
      r.tilt = readS8(len, buf, 8);
      break;

    case LAYOUT_REPORT_PADDED_16_BIT:
      if (len < 6) {
        return false;
      }
      r.buttons = buf[1];
      r.x = readS8(len, buf, 3);
      r.y = readS8(len, buf, 5);
      r.wheel = readS8(len, buf, 7);
      r.tilt = readS8(len, buf, 9);
      break;

    case LAYOUT_WHEEL_BOOT_8:
      if (len < 4) {
        return false;
      }
      r.buttons = buf[0];
      r.wheel = readS8(len, buf, 1);
      r.x = readS8(len, buf, 2);
      r.y = readS8(len, buf, 3);
      r.tilt = readS8(len, buf, 4);
      break;

    case LAYOUT_REPORT_WHEEL_BOOT_8:
      if (len < 5) {
        return false;
      }
      r.buttons = buf[1];
      r.wheel = readS8(len, buf, 2);
      r.x = readS8(len, buf, 3);
      r.y = readS8(len, buf, 4);
      r.tilt = readS8(len, buf, 5);
      break;

    case LAYOUT_BUTTONS16_BOOT_8:
      if (len < 4) {
        return false;
      }
      r.buttons = buf[0];
      r.x = readS8(len, buf, 2);
      r.y = readS8(len, buf, 3);
      r.wheel = readS8(len, buf, 4);
      r.tilt = readS8(len, buf, 5);
      break;

    case LAYOUT_REPORT_BUTTONS16_BOOT_8:
      if (len < 5) {
        return false;
      }
      r.buttons = buf[1];
      r.x = readS8(len, buf, 3);
      r.y = readS8(len, buf, 4);
      r.wheel = readS8(len, buf, 5);
      r.tilt = readS8(len, buf, 6);
      break;
  }

  uint8_t rawButtons = r.buttons;
  r.buttons &= 0x1F;
  bool hasMove = r.x != 0 || r.y != 0 || r.wheel != 0 || r.tilt != 0;
  bool saneMove = abs(r.x) <= 4096 && abs(r.y) <= 4096 && abs(r.wheel) <= 127 && abs(r.tilt) <= 127;
  bool plausibleButtons = (rawButtons & 0xE0) == 0;

  if (!saneMove || !plausibleButtons) {
    return false;
  }

  r.score = 1;
  if (hasMove) {
    r.score += 5;
  }
  if (r.x != 0 || r.y != 0) {
    r.score += 8;
  }
  if (r.x == 0 && r.y == 0 && r.wheel != 0) {
    r.score = r.score > 6 ? r.score - 6 : 1;
  }
  if (r.buttons) {
    r.score += 2;
  }
  if (layout == learnedLayout) {
    r.score += 4;
  }
  if (layout == LAYOUT_BOOT_8 || layout == LAYOUT_REPORT_BOOT_8) {
    r.score += 1;
  }
  if (layout == LAYOUT_16_BIT && looksLikeS16Pair(len, buf, 1, 2) && looksLikeS16Pair(len, buf, 3, 4)) {
    r.score += 9;
  }
  if (layout == LAYOUT_REPORT_16_BIT && looksLikeS16Pair(len, buf, 2, 3) && looksLikeS16Pair(len, buf, 4, 5)) {
    r.score += 9;
  }
  if (layout == LAYOUT_BOOT_8 && len >= 5 && looksLikeS16Pair(len, buf, 1, 2) && looksLikeS16Pair(len, buf, 3, 4)) {
    r.score = r.score > 6 ? r.score - 6 : 1;
  }
  if (layout == LAYOUT_REPORT_BOOT_8 && len >= 6 && looksLikeS16Pair(len, buf, 2, 3) && looksLikeS16Pair(len, buf, 4, 5)) {
    r.score = r.score > 6 ? r.score - 6 : 1;
  }

  *out = r;
  return true;
}

bool UniversalMouseParser::layoutHasReportId(Layout layout) const {
  return layout == LAYOUT_REPORT_BOOT_8 ||
         layout == LAYOUT_REPORT_16_BIT ||
         layout == LAYOUT_REPORT_PADDED_16_BIT ||
         layout == LAYOUT_REPORT_WHEEL_BOOT_8 ||
         layout == LAYOUT_REPORT_BUTTONS16_BOOT_8;
}

bool UniversalMouseParser::looksLikeReferencePadded(uint8_t len, const uint8_t *buf, bool reportId) const {
  uint8_t base = reportId ? 1 : 0;

  if ((uint16_t)base + 6 >= len) {
    return false;
  }

  uint8_t buttons = buf[base] & 0x1F;
  int8_t x = readS8(len, buf, base + 2);
  int8_t y = readS8(len, buf, base + 4);
  bool hasButtonsOrMove = buttons != 0 || x != 0 || y != 0;
  bool spacer1Ok = buf[base + 1] == 0x00 || buf[base + 1] == 0xFF;
  bool spacer2Ok = buf[base + 3] == 0x00 || buf[base + 3] == 0xFF;

  return spacer1Ok && spacer2Ok;
}

bool UniversalMouseParser::looksLikePaddedMotion(uint8_t len, const uint8_t *buf, uint8_t base) const {
  if ((uint16_t)base + 6 >= len) {
    return false;
  }

  int8_t bootX = readS8(len, buf, base + 1);
  int8_t bootY = readS8(len, buf, base + 2);
  int8_t paddedX = readS8(len, buf, base + 2);
  int8_t paddedY = readS8(len, buf, base + 4);

  bool bootLooksVerticalOnly = bootX == 0 && bootY != 0;
  bool paddedHasAxis = paddedX != 0 || paddedY != 0;
  bool firstSpacerLooksEmpty = buf[base + 1] == 0x00 || buf[base + 1] == 0xFF;

  return paddedHasAxis && (bootLooksVerticalOnly || firstSpacerLooksEmpty);
}

UniversalMouseParser::DecodedReport UniversalMouseParser::chooseReport(uint8_t len, const uint8_t *buf, bool isReportId) {
  DecodedReport referenceReport;
  DecodedReport empty = {0, 0, 0, 0, 0, 0, learnedLayout};

  if (isReportId && hasLearnedReportId && buf[0] != learnedReportId) {
    return empty;
  }

  if (isReportId &&
      len <= 8 &&
      !(looksLikeS16Pair(len, buf, 2, 3) && looksLikeS16Pair(len, buf, 4, 5)) &&
      decode(len, buf, LAYOUT_REPORT_BOOT_8, &referenceReport)) {
    referenceReport.score = 250;
    learnedLayout = LAYOUT_REPORT_BOOT_8;
    if (referenceReport.buttons || referenceReport.x || referenceReport.y || referenceReport.wheel || referenceReport.tilt) {
      learnedReportId = buf[0];
      hasLearnedReportId = true;
      learnedConfidence = 12;
    }
    return referenceReport;
  }

  if (isReportId &&
      looksLikeReferencePadded(len, buf, true) &&
      decode(len, buf, LAYOUT_REPORT_PADDED_16_BIT, &referenceReport)) {
    referenceReport.score = 255;
    learnedLayout = LAYOUT_REPORT_PADDED_16_BIT;
    if (referenceReport.buttons || referenceReport.x || referenceReport.y || referenceReport.wheel || referenceReport.tilt) {
      learnedReportId = buf[0];
      hasLearnedReportId = true;
      learnedConfidence = 12;
    }
    return referenceReport;
  }

  if (!isReportId &&
      looksLikeReferencePadded(len, buf, false) &&
      decode(len, buf, LAYOUT_PADDED_16_BIT, &referenceReport)) {
    referenceReport.score = 255;
    learnedLayout = LAYOUT_PADDED_16_BIT;
    learnedConfidence = 12;
    return referenceReport;
  }

  static const Layout layouts[] = {
    LAYOUT_PADDED_16_BIT,
    LAYOUT_REPORT_PADDED_16_BIT,
    LAYOUT_BOOT_8,
    LAYOUT_REPORT_BOOT_8,
    LAYOUT_WHEEL_BOOT_8,
    LAYOUT_REPORT_WHEEL_BOOT_8,
    LAYOUT_BUTTONS16_BOOT_8,
    LAYOUT_REPORT_BUTTONS16_BOOT_8,
    LAYOUT_16_BIT,
    LAYOUT_REPORT_16_BIT
  };

  DecodedReport best = {0, 0, 0, 0, 0, 0, learnedLayout};

  for (uint8_t i = 0; i < sizeof(layouts) / sizeof(layouts[0]); ++i) {
    DecodedReport candidate;
    if (isReportId != layoutHasReportId(layouts[i])) {
      continue;
    }

    if (!decode(len, buf, layouts[i], &candidate)) {
      continue;
    }

    if (candidate.layout == LAYOUT_PADDED_16_BIT && looksLikeReferencePadded(len, buf, false)) {
      candidate.score += 18;
    }

    if (candidate.layout == LAYOUT_REPORT_PADDED_16_BIT && looksLikeReferencePadded(len, buf, true)) {
      candidate.score += 14;
    }

    if (candidate.layout == LAYOUT_PADDED_16_BIT && looksLikePaddedMotion(len, buf, 0)) {
      candidate.score += 24;
    }

    if (candidate.layout == LAYOUT_REPORT_PADDED_16_BIT && looksLikePaddedMotion(len, buf, 1)) {
      candidate.score += 18;
    }

    if ((candidate.layout == LAYOUT_WHEEL_BOOT_8 || candidate.layout == LAYOUT_REPORT_WHEEL_BOOT_8) &&
        len >= 4 && buf[1] == 0 && (candidate.x != 0 || candidate.y != 0)) {
      candidate.score += 7;
    }

    if ((candidate.layout == LAYOUT_BUTTONS16_BOOT_8 || candidate.layout == LAYOUT_REPORT_BUTTONS16_BOOT_8) &&
        len >= 5 && (candidate.x != 0 || candidate.y != 0) && (buf[2] == 0 || buf[2] == 0xFF)) {
      candidate.score += 5;
    }

    if ((candidate.layout == LAYOUT_BOOT_8 || candidate.layout == LAYOUT_REPORT_BOOT_8) &&
        (candidate.x != 0 || candidate.y != 0) &&
        abs(candidate.x) <= 127 &&
        abs(candidate.y) <= 127) {
      candidate.score += 4;
    }

    if (isReportId && layoutHasReportId(candidate.layout)) {
      candidate.score += 12;
    }

    if (candidate.score > best.score) {
      best = candidate;
    }
  }

  bool hasInput = best.buttons || best.x || best.y || best.wheel || best.tilt;

  if (best.score > 0 && best.layout != learnedLayout) {
    if (learnedConfidence == 0 || best.score >= 6) {
      learnedLayout = best.layout;
      if (!isReportId || hasInput) {
        learnedConfidence = 12;
      }
    }
  } else if (learnedConfidence > 0) {
    --learnedConfidence;
  }

  if (best.score > 0 && hasInput && isReportId && layoutHasReportId(best.layout)) {
    learnedReportId = buf[0];
    hasLearnedReportId = true;
    learnedConfidence = 12;
  }

  return best;
}

void UniversalMouseParser::Parse(USBHID *hid, bool is_rpt_id, uint8_t len, uint8_t *buf) {
  (void)hid;

  if (!buf || len < 3) {
    return;
  }

  lastLen = len;
  uint8_t copyLen = min(len, (uint8_t)sizeof(lastReport));
  memcpy(lastReport, buf, copyLen);

  DecodedReport report = chooseReport(len, buf, is_rpt_id);
  if (report.score == 0) {
    return;
  }

  mouseEvents->buttons(report.buttons);

  if (report.x || report.y || report.wheel || report.tilt) {
    mouseEvents->move(report.x, report.y, report.wheel, report.tilt);
  }
}
