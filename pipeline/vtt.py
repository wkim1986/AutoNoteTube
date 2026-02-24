from webvtt import WebVTT, Caption

def sec_to_ts(sec: float):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"

def build_vtt(segments):
    vtt = WebVTT()
    for s in segments:
        vtt.captions.append(
            Caption(sec_to_ts(s["start"]), sec_to_ts(s["end"]), s["text"])
        )
    return vtt
