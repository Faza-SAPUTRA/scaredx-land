# UniversalRawHIDMouse

Sketch baru berbasis `HIDUniversal` + `RawHID` untuk Arduino Leonardo/Micro dengan USB Host Shield.
Folder `1Arduino` tidak diubah.

## Target

- PC ke Arduino memakai RawHID saja.
- Mouse fisik dibaca lewat USB Host Shield dengan parser yang lebih fleksibel dari boot mouse lama.
- Mendukung layout umum: boot 8-bit, report-ID + boot 8-bit, 16-bit little-endian, dan layout 16-bit berpadded seperti referensi `hidmousereport`.
- Fantech Helios UX3 memakai tombol di byte pertama, lalu X/Y signed 16-bit little-endian. Report mouse boot pendek tetap memakai X/Y signed 8-bit.
- Mouse gaming dengan report ID seperti VGN RE SE+ dideteksi lewat parser adaptif agar byte report ID tidak salah dibaca sebagai tombol/axis.
- Razer dan mouse gaming multi-report lain dikunci ke report ID mouse yang valid supaya report vendor tidak membuat gerakan random.
- Report 8-bit Razer diprioritaskan atas tebakan padded/16-bit palsu agar axis X/Y dan arah negatif tidak ketukar.
- Gerakan besar dipecah ke chunk `-127..127` supaya tidak kepotong oleh `Mouse.move()`.

## RawHID commands

Packet tetap 64 byte. Byte pertama adalah command.

- `0x01`: discovery, balas `"Optical_Mouse"` agar kompatibel dengan `mouse.py`.
- `0x02`: move, `int16 x` di byte `1..2`, `int16 y` di byte `3..4`.
- `0x03`: left down.
- `0x04`: left up.
- `0x05`: wheel, `int8 wheel` di byte `1`.
- `0x06`: set aim scale, `uint16 permille` di byte `1..2`, range `100..4000`.
- `0x07`: set physical mouse passthrough scale, `uint16 permille` di byte `1..2`, range `100..4000`.
- `0x08`: release all mouse buttons.
- `0x09`: debug report, balas `"Mouse_Report"`, active layout di byte `16`, report length di byte `17`, raw report terakhir di byte `24..39`.

## DPI note

DPI fisik mouse gaming biasanya vendor-specific dan tidak bisa disetel universal dari USB HID standar.
Command `0x06` dan `0x07` adalah firmware-side scaling, bukan mengganti DPI hardware mouse.
