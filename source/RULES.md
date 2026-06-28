# Workspace Rules for ScaredX: Safe & Non-Intrusive OS Engineering

## 1. CORE PHILOSOPHY
This workspace develops `ScaredX`, a legitimate computer-vision and hardware-control application using Python and Arduino HID. 
To ensure the safety of our users and prevent false-positive flags from aggressive OS-level security software or anti-cheats (like Vanguard), all code must strictly adhere to non-intrusive engineering, transparency, and clean Object-Oriented Programming (OOP) principles. 
**Never generate obfuscated code or employ anti-detection techniques. Write clean, standard, and highly observable code.**

## 2. STRICT LIBRARY & API USAGE GOVERNANCE

### A. Input Interception & Automation (CRITICAL)
- **NO GLOBAL HOOKS:** Do not use `keyboard.add_hotkey()` or any module that implements `SetWindowsHookEx` globally. Global hooks are highly intrusive and frequently flagged by security software.
- **PASSIVE POLLING ONLY:** For reading key states, strictly use passive polling methods like `ctypes.windll.user32.GetAsyncKeyState()`. Only poll when necessary.
- **NO VIRTUAL INPUTS:** NEVER use `pyautogui`, `pynput`, or `win32api.mouse_event` for active system inputs. These inject synthetic events into the OS stack which is unsafe.
- **HARDWARE ROUTING:** All physical actions (mouse movements, clicks) MUST be securely routed through the external Arduino device via the `hidapi` or `pyserial` library.

### B. Screen Capture & Computer Vision
- **Library:** Use `mss` for screen capture and `opencv-python` / `numpy` for image processing.
- **Resource Management:** Screen capture loops must be optimized. Always include explicit loop throttling (e.g., `time.sleep()`) to prevent the application from behaving like a CPU/Memory resource hog. 
- **Targeted Capture:** Only capture the specific bounding box required. Never capture the entire screen repeatedly unless explicitly requested by the user for a specific feature.
- **Headless Execution:** Do not instantiate OpenCV windows (`cv2.imshow()`) in the main production loop to avoid intrusive overlay behaviors.

## 3. STRUCTURAL & CODE QUALITY STANDARDS

### A. Object-Oriented Design
- Structure the application using clean OOP concepts (Encapsulation, Inheritance, Polymorphism). 
- Separate concerns strictly: The Vision/Capture module, the Calculation/Logic module, and the Hardware/HID Communication module must be distinct classes/objects.
- Ensure all hardware handles (serial ports, HID devices) and system resources are properly closed/released using `__del__` methods or context managers (`with` statements).

### B. Transparency & Naming Conventions
- **No Obfuscation:** Variables, classes, and methods must have clear, literal, and descriptive names (e.g., `HardwareController`, `VisionProcessor`, `calculate_trajectory`).
- Do not use "dummy" names or attempt to hide the application's intent. Transparency is key to avoiding heuristic behavioral flags.

### C. Error Handling & Logging
- Ensure graceful degradation. If the Arduino is disconnected or `mss` fails to capture, the application must catch the exception, log it cleanly, and shut down safely without hanging the OS.
- Keep terminal output clean and informative using `colorama` or `termcolor`. Log application states, not excessive memory/coordinate dumps.