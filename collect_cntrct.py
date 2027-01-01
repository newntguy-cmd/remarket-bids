"""조달청 계약정보(공사)에서 착공일·준공일·계약 업체를 모아 docs/cntrct.json 에 쌓습니다.
낙찰 공고번호(ntceNo)로 낙찰 현장과 이어 붙입니다."""
import os, json, re, time, urllib.request, urllib.parse, datetime as dt

KEY = os.environ["DATA_GO_KR_KEY"]
URL = "https://apis.data.go.kr/1230000/ao/CntrctInfoService/getCntrctInfoListCnstwk"
OUT = "docs/cntrct.json"
KST = dt.timezone(dt.timedelta(hours=9))
DAYS = int(os.environ.get("DAYS") or 3)
KEEP = 240  # 계약일 기준 보관 일수


def corp(s):
    """'[1^주계약업체^단독^이름^대표^국가^지분^이름^^사업자번호],[2^...]' → [(이름, 사업자번호, 지분)]"""
    out = []
    for p in re.findall(r"\[([^\]]*)\]", s or ""):
        f = p.split("^")
        if len(f) >= 4 and f[3].strip():
            out.append((f[3].strip(), re.sub(r"\D", "", f[-1]) if len(f) >= 10 else "", f[6] if len(f) > 6 else ""))
    return out


def fetch(bgn, end):
    items, page = [], 1
    while True:
        q = {"serviceKey": KEY, "pageNo": page, "numOfRows": 999, "type": "json", "inqryDiv": "1", "inqryBgnDt": bgn, "inqryEndDt": end}
        for t in range(4):
            try:
                d = json.loads(urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q, safe="%"), timeout=90).read().decode())
                break
            except Exception as e:
                print("재시도", page, str(e)[:120]); time.sleep(5 * (t + 1))
        else:
            return items
        b = d.get("response", {}).get("body", {}) or {}
        it = b.get("items") or []
        if isinstance(it, dict): it = it.get("item") or []
        if isinstance(it, dict): it = [it]
        items += it
        if page * 999 >= int(b.get("totalCount") or 0) or not it:
            return items
        page += 1


def main():
    try:
        db = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        db = {}
    now = dt.datetime.now(KST)
    n = 0
    for k in range(DAYS, -1, -1):
        day = (now - dt.timedelta(days=k)).strftime("%Y%m%d")
        rows = fetch(day + "0000", day + "2359")
        for r in rows:
            no = (r.get("ntceNo") or "").strip()
            if not no:
                continue
            cs = corp(r.get("corpList"))
            db[no] = {
                "cs": r.get("cbgnDate") or "", "ce": r.get("ttalCcmpltDate") or r.get("thtmCcmpltDate") or "",
                "cd": r.get("cntrctCnclsDate") or r.get("cntrctDate") or "",
                "ca": int(float(r.get("totCntrctAmt") or 0)) if (r.get("totCntrctAmt") or "").replace(".", "").isdigit() else 0,
                "cc": [c[0] for c in cs][:6], "cb": [c[1] for c in cs][:6],
            }
            n += 1
        print(day, "계약", len(rows))
    cut = (now - dt.timedelta(days=KEEP)).strftime("%Y-%m-%d")
    db = {k: v for k, v in db.items() if (v.get("cd") or "9") >= cut}
    os.makedirs("docs", exist_ok=True)
    json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("저장", len(db), "건 (이번에", n, "건 갱신)")


if __name__ == "__main__":
    main()
