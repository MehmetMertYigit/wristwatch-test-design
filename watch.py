from datetime import datetime, timedelta
import sys

def reset():
    return datetime(2026, 6, 15, 12), 0, "06:30", "OFF", 0, "ZERO"

now, mode, alarm, flag, sec, state = reset()
for line in sys.stdin:
    cmd, *args = line.split()
    mark = ""
    try:
        if cmd == "RESET":
            now, mode, alarm, flag, sec, state = reset()
        elif cmd == "MODE":
            mode = (mode + 1) % 3
        elif cmd == "TIME" and mode == 0:
            h, m, s = map(int, args[0].split(":"))
            now = now.replace(hour=h, minute=m, second=s)
        elif cmd == "DATE" and mode == 0:
            y, m, d = map(int, args[0].split("-"))
            now = now.replace(year=y, month=m, day=d)
        elif cmd == "ALARM" and mode == 1:
            alarm, flag = args
        elif cmd == "TOGGLE" and mode == 2:
            state = "PAUSE" if state == "RUN" else "RUN"
        elif cmd == "CLEAR" and mode == 2:
            if state != "RUN":
                sec, state = 0, "ZERO"
        elif cmd == "TICK":
            now += timedelta(seconds=1)
            if state == "RUN":
                sec += 1
            if flag == "ON" and now.strftime("%H:%M:%S") == alarm + ":00":
                mark = " RING"
        else:
            raise ValueError
    except ValueError:
        mark = " ERR"
    face = [f"CLOCK {now}", f"ALARM {alarm} {flag}", f"SW {sec} {state}"]
    print(face[mode] + mark, flush=True)
