import os, json, urllib.request, urllib.parse
key = os.environ["DATA_GO_KR_KEY"]
H = "https://apis.data.go.kr/1230000/ao/CntrctInfoService/"
for op in ("getCntrctInfoListCnstwk", "getCntrctInfoListCnstwkPPSSrch"):
    for div in ("1",):
        q = {"serviceKey": key, "pageNo": 1, "numOfRows": 2, "type": "json", "inqryDiv": div, "inqryBgnDt": "202612150000", "inqryEndDt": "202612172359"}
        url = H + op + "?" + urllib.parse.urlencode(q, safe="%")
        try:
            d = json.loads(urllib.request.urlopen(url, timeout=60).read().decode())
            b = d.get("response", {}).get("body", {})
            print(op, div, "total", b.get("totalCount"))
            it = b.get("items") or []
            if isinstance(it, dict): it = it.get("item") or []
            if it: print(json.dumps(it[0], ensure_ascii=False)[:3000])
        except Exception as e:
            print(op, div, "ERR", str(e)[:200])
