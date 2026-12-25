Import("env")

from pathlib import Path

# The sketch requires a 16 KB Arduino loop stack. platformio.ini already sets
# CONFIG_ARDUINO_LOOP_STACK_SIZE_OVERRIDE=16384, but the Arduino-ESP32
# sdkconfig.h files hard-code 8192 unless they honor that override.
_STACK_DEFINE = "#define CONFIG_ARDUINO_LOOP_STACK_SIZE 8192"
_STACK_OVERRIDE = """#if defined(CONFIG_ARDUINO_LOOP_STACK_SIZE_OVERRIDE)
#define CONFIG_ARDUINO_LOOP_STACK_SIZE CONFIG_ARDUINO_LOOP_STACK_SIZE_OVERRIDE
#else
#define CONFIG_ARDUINO_LOOP_STACK_SIZE 8192
#endif"""


def _enable_loop_stack_override():
    framework_dir = env.PioPlatform().get_package_dir("framework-arduinoespressif32")
    if not framework_dir:
        return
    for sdkconfig in Path(framework_dir).rglob("sdkconfig.h"):
        text = sdkconfig.read_text(encoding="utf-8", errors="replace")
        if "CONFIG_ARDUINO_LOOP_STACK_SIZE_OVERRIDE" in text:
            continue
        if _STACK_DEFINE not in text:
            continue
        sdkconfig.write_text(text.replace(_STACK_DEFINE, _STACK_OVERRIDE, 1), encoding="utf-8")


_enable_loop_stack_override()

# Single action/command per 1 target
env.AddCustomTarget("sysenv", None, 'python -c "import os; print(os.environ)"')

# Multiple actions
env.AddCustomTarget(
    name="pioenv",
    dependencies=None,
    actions=[
        "pio --version",
        "python --version"
    ],
    title="Core Env",
    description="Show PlatformIO Core and Python versions"
)
