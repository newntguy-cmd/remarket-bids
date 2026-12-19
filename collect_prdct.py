"""낙찰 업체별 조달청 등록 정보(공급 물품·등록 업종)를 모아 docs/prdct.json 에 쌓습니다.
최근 낙찰 업체부터 채우고, 한 번 받은 업체는 60일 뒤에 다시 받습니다."""
import os, json, time, urllib.request, urllib.parse, datetime as dt

KEY = urllib.parse.unquote(os.environ["DATA_GO_KR_KEY"].strip())
H = "https://apis.data.go.kr/1230000/ao/UsrInfoService02/"
OUT = "docs/prdct.json"
MAX = int(os.environ.get("MAX") or 2500)
KST = dt.timezone(dt.timedelta(hours=9))


def get(op, b):
    out, page = [], 1
    while page <= 5:
        q = {"serviceKey": KEY, "pageNo": page, "numOfRows": 100, "type": "json", "inqryDiv": "1", "bizno": b}
        for t in range(3):
            try:
                j = json.loads(urllib.request.urlopen(H + op + "?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote), timeout=30).read().decode())
                break
            except Exception as e:
                err = str(e); time.sleep(3 * (t + 1))
        else:
            raise RuntimeError(err)
        if "response" not in j:
            raise RuntimeError(json.dumps(j, ensure_ascii=False)[:200])
        body = j["response"].get("body") or {}
        it = body.get("items") or []
        if isinstance(it, dict): it = it.get("item") or []
        if isinstance(it, dict): it = [it]
        out += it
        if page * 100 >= int(body.get("totalCount") or 0) or not it:
            break
        page += 1
    return out


def main():
    try:
        db = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        db = {}
    pub = json.load(open("docs/public.json", encoding="utf-8"))
    items = sorted(pub.get("items", []), key=lambda r: r.get("d") or "", reverse=True)
    order, seen = [], set()
    for r in items:
        b = r.get("b")
        if b and b not in seen:
            seen.add(b); order.append(b)
    today = dt.datetime.now(KST).date()
    old = (today - dt.timedelta(days=60)).isoformat()
    need = [b for b in order if (db.get(b) or {}).get("u", "") < old][:MAX]
    print(f"낙찰 업체 {len(order)}곳, 이번에 받을 곳 {len(need)}곳")
    got = fail = 0
    for b in need:
        try:
            ps = get("getPrcrmntCorpSplyPrdctInfo02", b)
            ls = get("getPrcrmntCorpIndstrytyInfo02", b)
        except Exception as e:
            fail += 1
            print("실패", b, str(e)[:160])
            if fail >= 30 and got == 0:
                break
            if fail >= 200:
                break
            continue
        ps.sort(key=lambda x: (x.get("rprsntPrdctClsfcNoNmYn") != "Y", x.get("mnfctYn") != "Y", x.get("dtilPrdctClsfcNoNm") or ""))
        p = []
        for x in ps:
            n = (x.get("dtilPrdctClsfcNoNm") or "").strip()
            if n and n not in [y[0] for y in p]:
                p.append([n, 1 if x.get("mnfctYn") == "Y" else 0])
        ls.sort(key=lambda x: (x.get("rprsntIndstrytyYn") != "Y", x.get("indstrytyNm") or ""))
        l = []
        for x in ls:
            n = (x.get("indstrytyNm") or "").strip()
            if n and n not in l:
                l.append(n)
        db[b] = {"u": today.isoformat(), "p": p[:60], "l": l[:30]}
        got += 1
    keep = set(order)
    db = {k: v for k, v in db.items() if k in keep}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print(f"받음 {got}곳, 실패 {fail}곳, 저장 {len(db)}곳 (물품 있는 곳 {sum(1 for v in db.values() if v['p'])}, 업종 있는 곳 {sum(1 for v in db.values() if v['l'])})")


if __name__ == "__main__":
    main()
