#include <Mouse.h>
#include <hiduniversal.h>
#include <SPI.h>
#include "hidmouserptparser.h"

USB Usb;
HIDUniversal Hid(&Usb);
HIDMouseEvents MouEvents;
HIDMouseReportParser Mou(&MouEvents);

signed char delta[3] = {0, 0, 0};
int jump = 127; // Maximum movement per Mouse.move() call

void setup() {
    Mouse.begin();
    Serial.begin(115200);
    Serial.println("Start");
    Serial.setTimeout(1); // Minimize serial read delay
    if (Usb.Init() == -1) {
        Serial.println("OSC did not start.");
        delay(200);
    }

    if (!Hid.SetReportParser(0, &Mou)) {
        Serial.println("Error setting report parser.");
    }
}

void loop() {
    delta[0] = 0;
    delta[1] = 0;
    delta[2] = 0;
    Usb.Task();

    if (Serial.available() >= 1) { // Check if at least one byte is available
        char inChar = Serial.read();
        if (inChar == 'M') {
            // Wait for two bytes (x and y coordinates)
            while (Serial.available() < 2) {
                // Small delay to wait for data
                delayMicroseconds(100);
            }
            Serial.readBytes((char *)&delta, 2); // Read x and y into delta

            // Handle large movements with jump limit
            int dx = delta[0];
            int dy = delta[1];

            // Process X movement
            if (dx > 0) {
                while (dx > jump) {
                    Mouse.move(jump, 0, 0);
                    dx -= jump;
                }
                Mouse.move(dx, 0, 0);
            } else if (dx < 0) {
                while (dx < -jump) {
                    Mouse.move(-jump, 0, 0);
                    dx += jump;
                }
                Mouse.move(dx, 0, 0);
            }

            // Process Y movement
            if (dy > 0) {
                while (dy > jump) {
                    Mouse.move(0, jump, 0);
                    dy -= jump;
                }
                Mouse.move(0, dy, 0);
            } else if (dy < 0) {
                while (dy < -jump) {
                    Mouse.move(0, -jump, 0);
                    dy += jump;
                }
                Mouse.move(0, dy, 0);
            }
        } else if (inChar == 'C') {
            Mouse.click(); // Perform a left-click
        }
    }
}

// Event handlers (same as original code)
void onButtonDown(uint16_t buttonId) {
    Mouse.press(buttonId);
    Serial.print("Button ");
    switch (buttonId) {
        case MOUSE_LEFT:
            Serial.print("MOUSE_LEFT");
            break;
        case MOUSE_RIGHT:
            Serial.print("MOUSE_RIGHT");
            break;
        case MOUSE_MIDDLE:
            Serial.print("MOUSE_MIDDLE");
            break;
        case MOUSE_BUTTON4:
            Serial.print("MOUSE_BUTTON4");
            break;
        case MOUSE_BUTTON5:
            Serial.print("MOUSE_BUTTON5");
            break;
        default:
            Serial.print("OTHER_BUTTON");
            break;
    }
    Serial.println(" pressed");
}

void onButtonUp(uint16_t buttonId) {
    Mouse.release(buttonId);
    Serial.print("Button ");
    switch (buttonId) {
        case MOUSE_LEFT:
            Serial.print("MOUSE_LEFT");
            break;
        case MOUSE_RIGHT:
            Serial.print("MOUSE_RIGHT");
            break;
        case MOUSE_MIDDLE:
            Serial.print("MOUSE_MIDDLE");
            break;
        case MOUSE_BUTTON4:
            Serial.print("MOUSE_BUTTON4");
            break;
        case MOUSE_BUTTON5:
            Serial.print("MOUSE_BUTTON5");
            break;
        default:
            Serial.print("OTHER_BUTTON");
            break;
    }
    Serial.println(" released");
}

void onTiltPress(int8_t tiltValue) {
    Serial.print("Tilt pressed: ");
    Serial.println(tiltValue);
}

void onMouseMove(int8_t xMovement, int8_t yMovement, int8_t scrollValue) {
    Mouse.move(xMovement, yMovement, scrollValue);
    Serial.print("Mouse moved:\t");
    Serial.print(xMovement);
    Serial.print("\t");
    Serial.print(yMovement);
    Serial.print("\t");
    Serial.println(scrollValue);
}