# 3. System architecture and signal flow

[Main report](../REPORT.md) · [Documentation index](../README.md)

The system has two sides and one barrier.

```
PIT SIDE                        6 mm 316L LID                    SURFACE SIDE
meter / MCU / piezo driver  →  acoustic signal  →  piezo receiver
                                                        ↓
                                                   wake detector
                                                        ↓
                                                       MCU
                                                        ↓
                                                  LoRa transceiver
                                                        ↓
                                                  133 mm antenna
                                                        ↓
                                                   LoRa gateway
```

The pit side is mains-powered. It drives a piezo transducer at about 10 kHz. The acoustic signal crosses the steel tray floor. A second piezo transducer on the tag receives the signal.

The tag is **not powered by the piezo**. The piezo carries signal only. The tag has its own battery, MCU, wake detector, and LoRa radio. The lid is a **passive reflector** for the antenna. The lid is not an active ground plane.

The signal flow has five layers:

1. **Physical layer:** pit unit, piezo pair, steel tray floor, boss, tag, antenna.
2. **Acoustic layer:** 10 kHz carrier, transducer conversion, contact, plate modes.
3. **Digital layer:** detection, demodulation, framing, LoRa packet, ACK.
4. **Power layer:** mains pit supply, tag battery, signal-only piezo.
5. **RF layer:** 865 MHz LoRa from the tag to the gateway.

The tag is a cross-PHY bridge. It receives acoustically and transmits by radio. It does not relay the acoustic waveform directly.

---
