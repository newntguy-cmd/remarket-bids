"""개찰 결과의 기초금액·예정가격(복수예비가격 15개·추첨 번호)을 모아 사정률(예정가격 ÷ 기초금액)을 쌓습니다.
docs/sajung.json: {공고번호: [개찰일, 기초금액, 예정가격, 추첨된 예가 번호들, 기준(행자부/조달청 등)]}"""
import os, json, time, urllib.request, urllib.parse, datetime as dt

KEY = urllib.parse.unquote(os.environ["DATA_GO_KR_KEY"].strip())
URL = "https://apis.data.go.kr/1230000/as/ScsbidInfoService/getOpengResultListInfoCnstwkPreparPcDetail"
BURL = "https://apis.data.go.kr/1230000/ad/BidPublicInfoService/getBidPblancListInfoCnstwkBsisAmount"
BOUT = "docs/bsis.json"
OUT = "docs/sajung.json"
DAYS = int(os.environ.get("DAYS") or 3)
KEEP = 400
KST = dt.timezone(dt.timedelta(hours=9))


def page(b, e, p, url=None):
    url = url or URL
    q = {"serviceKey": KEY, "type": "json", "pageNo": p, "numOfRows": 999, "inqryDiv": "1", "inqryBgnDt": b, "inqryEndDt": e}
    for t in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url + "?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote), timeout=60).read().decode())
            body = j["response"]["body"]
            it = body.get("items") or []
            if isinstance(it, dict): it = it.get("item") or []
            return it, int(body.get("totalCount") or 0)
        except Exception as ex:
            err = ex; time.sleep(4 * (t + 1))
    raise RuntimeError(str(err)[:150])


def main():
    try:
        db = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        db = {}
    today = dt.datetime.now(KST).date()
    tmp = {}
    for k in range(DAYS):
        day = today - dt.timedelta(days=k)
        s = day.strftime("%Y%m%d")
        p, n = 1, 0
        while True:
            try:
                its, tot = page(s + "0000", s + "2359", p)
            except Exception as ex:
                print("실패", s, p, ex); break
            for x in its:
                no = x.get("bidNtceNo")
                if not no: continue
                r = tmp.setdefault(no, {"d": (x.get("rlOpengDt") or "")[:10], "b": x.get("bssamt") or "", "p": x.get("plnprc") or "", "w": x.get("bidwinrSlctnAplBssCntnts") or "", "dr": []})
                if x.get("drwtYn") == "Y" and x.get("compnoRsrvtnPrceSno"):
                    try: r["dr"].append(int(x["compnoRsrvtnPrceSno"]))
                    except ValueError: pass
            n += len(its)
            if p * 999 >= tot or not its: break
            p += 1
        print(s, n, "행")
    add = 0
    for no, r in tmp.items():
        try:
            b, pl = int(r["b"]), int(r["p"])
        except ValueError:
            continue
        if b <= 0 or pl <= 0: continue
        db[no] = [r["d"], b, pl, sorted(set(r["dr"])), r["w"]]
        add += 1
    cut = (today - dt.timedelta(days=KEEP)).isoformat()
    db = {k: v for k, v in db.items() if v[0] >= cut}
    json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"이번 {add}건, 누적 {len(db)}건")


def bsis():
    """진행 중인 공고의 기초금액(입찰 전 공개) — 최근 12일 등록분"""
    try:
        db = json.load(open(BOUT, encoding="utf-8"))
    except Exception:
        db = {}
    today = dt.datetime.now(KST).date()
    n = 0
    for k in range(12):
        s = (today - dt.timedelta(days=k)).strftime("%Y%m%d")
        p = 1
        while True:
            try:
                its, tot = page(s + "0000", s + "2359", p, BURL)
            except Exception as ex:
                print("기초금액 실패", s, ex); break
            for x in its:
                try:
                    b = int(x.get("bssamt") or 0)
                except ValueError:
                    b = 0
                if b > 0 and x.get("bidNtceNo"):
                    db[x["bidNtceNo"]] = [b, x.get("rsrvtnPrceRngBgnRate") or "", x.get("rsrvtnPrceRngEndRate") or "", (x.get("inptDt") or "")[:10]]
                    n += 1
            if p * 999 >= tot or not its: break
            p += 1
    cut = (today - dt.timedelta(days=60)).isoformat()
    db = {k: v for k, v in db.items() if (v[3] or "9") >= cut}
    json.dump(db, open(BOUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"기초금액 {n}건, 누적 {len(db)}건")


if __name__ == "__main__":
    main()
    bsis()
