import urllib.request
for s in (3,1):
  u=f"https://www.g2b.go.kr/pn/pnp/pnpe/UntyAtchFile/downloadFile.do?bidPbancNo=R26BK01839288&bidPbancOrd=000&fileType=&fileSeq={s}&prcmBsneSeCd=07"
  r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=60)
  print("==",s,dict(r.headers))
