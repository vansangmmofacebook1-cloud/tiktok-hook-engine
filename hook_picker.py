import os
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
from pain_bank import PAIN_BANK
from fetch_signals import fetch_daily_signals


USED_LOG = "used_hooks.csv"
ANGLE_ORDER = ["pain", "dissonance", "belief", "curiosity", "reframe"]


def load_used_log(path: str = USED_LOG) -> pd.DataFrame:
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return pd.read_csv(path)
    return pd.DataFrame(columns=[
        "date_vn", "pain_id", "pillar", "angle", "pain", "mechanism", "hook", "signal_source", "signal_headline"
    ])


def pick_daily_hook(log_path: str = USED_LOG) -> dict:
    now_str = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d %H:%M:%S")
    df = load_used_log(log_path)

    used_pairs = set()
    used_pains = set()
    last_pillar = None

    if not df.empty:
        for _, row in df.iterrows():
            used_pairs.add((str(row.get("pain_id", "")), str(row.get("angle", ""))))
        for pid in df["pain_id"].dropna().unique():
            pid_str = str(pid)
            angles_used = set(df[df["pain_id"] == pid_str]["angle"].astype(str))
            if len(angles_used) >= len(ANGLE_ORDER):
                used_pains.add(pid_str)
        last_pillar = str(df.iloc[-1].get("pillar", ""))

    signals = fetch_daily_signals()
    signal_by_pillar = {}
    for s in signals:
        signal_by_pillar.setdefault(s["pillar"], []).append(s)

    selected = None
    for fallback_ignore_pillar in [False, True]:
        for item in PAIN_BANK:
            pid = item["id"]
            if pid in used_pains:
                continue
            if not fallback_ignore_pillar and last_pillar and item["pillar"] == last_pillar:
                continue

            for ang in ANGLE_ORDER:
                if (pid, ang) not in used_pairs:
                    hook_text = item["angles"].get(ang) or item["angles"]["pain"]
                    sig_list = signal_by_pillar.get(item["pillar"], []) or signals
                    top_sig = sig_list[0] if sig_list else {"source": "NONE", "headline": ""}
                    selected = {
                        "date_vn": now_str,
                        "pain_id": pid,
                        "pillar": item["pillar"],
                        "angle": ang,
                        "pain": item["pain"],
                        "mechanism": item["mechanism"],
                        "hook": hook_text,
                        "signal_source": top_sig.get("source", ""),
                        "signal_headline": top_sig.get("headline", ""),
                    }
                    break
            if selected:
                break
        if selected:
            break

    if not selected:
        item = PAIN_BANK[0]
        ang = ANGLE_ORDER[0]
        selected = {
            "date_vn": now_str,
            "pain_id": item["id"],
            "pillar": item["pillar"],
            "angle": ang,
            "pain": item["pain"],
            "mechanism": item["mechanism"],
            "hook": item["angles"][ang],
            "signal_source": "SYSTEM",
            "signal_headline": "CYCLE_RESET",
        }

    updated_df = pd.concat([df, pd.DataFrame([selected])], ignore_index=True)
    updated_df.to_csv(log_path, index=False, encoding="utf-8-sig")
    return selected


def main():
    res = pick_daily_hook()
    print(f"HOOK HÔM NAY : {res['hook']}")
    print(f"Nỗi đau      : [{res['pain_id']}] {res['pain']}")
    print(f"Mảng & Góc   : {res['pillar']} | {res['angle']}")
    print(f"Cơ chế tâm lý : {res['mechanism']}")
    if res["signal_headline"]:
        print(f"Tín hiệu ({res['signal_source']}): {res['signal_headline']}")
    print(f"Đã lưu lịch sử -> {USED_LOG}")


if __name__ == "__main__":
    main()
