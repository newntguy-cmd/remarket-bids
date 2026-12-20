"""낙찰 현장의 입찰공고 '내역서' 엑셀을 받아 주요 품목(품명·규격·단위·수량·금액)을 뽑아
docs/nx/NN.json(공고번호 끝 두 자리별)에 쌓습니다. 한 번 처리한 공고는 다시 받지 않습니다."""
import os, io, re, json, time, urllib.request

MAX = int(os.environ.get("MAX") or 600)
OUTD = "docs/nx"
DONE = "docs/nx_done.json"
TOP = 60


def num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[,\s]", "", str(v))
    try:
        return float(s)
    except ValueError:
        return None


def norm(s):
    return re.sub(r"\s+", "", str(s or ""))


def sheets(b, name):
    if name.lower().endswith(".xls") or b[:4] == b"\xd0\xcf\x11\xe0":
        import xlrd
        wb = xlrd.open_workbook(file_contents=b)
        for sh in wb.sheets():
            yield sh.name, (sh.row_values(i) for i in range(sh.nrows))
    else:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
        for ws in wb.worksheets:
            yield ws.title, ws.iter_rows(values_only=True)


def parse(b, name):
    agg = {}
    for title, rows in sheets(b, name):
        t = norm(title)
        if any(k in t for k in ("원가", "집계", "총괄", "일위", "단가산출", "산출")):
            continue
        col = None
        for i, row in enumerate(rows):
            row = list(row)
            if col is None:
                cells = [norm(c) for c in row]
                if any("품명" in c or c == "공종" or "명칭" in c for c in cells) and any("수량" in c for c in cells):
                    def find(*ks):
                        for j, c in enumerate(cells):
                            if any(k in c for k in ks):
                                return j
                        return None
                    col = {"n": find("품명", "명칭", "공종"), "s": find("규격"), "u": find("단위"), "q": find("수량"), "t": None}
                    hs = [j for j, c in enumerate(cells) if "합계" in c]
                    col["t"] = hs[-1] if hs else None
                if i > 40 and col is None:
                    break
                continue
            g = lambda k: row[col[k]] if col[k] is not None and col[k] < len(row) else None
            n = str(g("n") or "").strip()
            q = num(g("q"))
            if not n or q is None or q <= 0 or re.match(r"^[\[\(]?\s*(합\s*계|소\s*계|계)\b", n) or re.match(r"^\d{4,}\s", n):
                continue
            s = str(g("s") or "").strip()
            u = str(g("u") or "").strip()
            if u in ("인", "명") or n.replace(" ", "") in ("기계공사", "전기공사", "건축공사", "토목공사", "조경공사", "통신공사", "소방공사"):
                continue
            amt = 0.0
            if col["t"] is not None and col["t"] + 1 < len(row):
                amt = num(row[col["t"] + 1]) or 0.0  # 합계(단가, 금액) 중 금액
            k = (n[:60], s[:60], u[:10])
            a = agg.setdefault(k, [0.0, 0.0])
            a[0] += q
            a[1] += amt
    items = sorted(agg.items(), key=lambda kv: (-kv[1][1], -kv[1][0]))
    return [[k[0], k[1], k[2], round(v[0], 3), round(v[1])] for k, v in items[:TOP]], len(agg)


def main():
    files = json.load(open("docs/bidfiles.json", encoding="utf-8"))
    pub = json.load(open("docs/public.json", encoding="utf-8"))
    try:
        done = json.load(open(DONE, encoding="utf-8"))
    except Exception:
        done = {}
    os.makedirs(OUTD, exist_ok=True)
    parts = {}
    for f in os.listdir(OUTD):
        if f.endswith(".json"):
            parts[f[:-5]] = json.load(open(os.path.join(OUTD, f), encoding="utf-8"))
    items = sorted(pub.get("items", []), key=lambda r: r.get("d") or "", reverse=True)
    todo = []
    for r in items:
        k = r.get("id") or ""
        fl = files.get(k) or files.get("T" + k) or []
        nx = [(n, u) for n, u in fl if "내역" in n and re.search(r"\.xlsx?$", n, re.I)]
        if nx and k not in done:
            todo.append((k, nx[0]))
    print(f"내역서 있는 낙찰 현장 중 새로 처리할 곳 {len(todo)}곳 (이번 최대 {MAX})")
    ok = bad = 0
    for k, (n, u) in todo[:MAX]:
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            rows, total = parse(b, n)
            d = (re.sub(r"\D", "", k.split("-")[0]) or "00")[-2:].rjust(2, "0")
            if rows:
                parts.setdefault(d, {})[k] = {"f": n, "n": total, "r": rows}
                ok += 1
            done[k] = 1 if rows else 0
        except Exception as e:
            bad += 1
            print("실패", k, n[:40], str(e)[:100])
            if bad > 80 and ok == 0:
                break
        time.sleep(0.3)
    keep = {r.get("id") for r in items}
    for d, m in parts.items():
        m = {k: v for k, v in m.items() if k in keep}
        json.dump(m, open(os.path.join(OUTD, d + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    done = {k: v for k, v in done.items() if k in keep}
    json.dump(done, open(DONE, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"품목 뽑음 {ok}곳, 실패 {bad}곳, 누적 {sum(len(m) for m in parts.values())}곳")


if __name__ == "__main__":
    main()
