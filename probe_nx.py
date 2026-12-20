import urllib.request,io,sys
u="https://www.g2b.go.kr/pn/pnp/pnpe/UntyAtchFile/downloadFile.do?bidPbancNo=R26BK01839288&bidPbancOrd=000&fileType=&fileSeq=3&prcmBsneSeCd=07"
r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0","Referer":"https://www.g2b.go.kr/"}),timeout=60)
b=r.read();print("== size",len(b),r.headers.get("Content-Type"),b[:8])
import openpyxl
wb=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
for ws in wb.worksheets[:4]:
  print("== sheet",ws.title)
  for i,row in enumerate(ws.iter_rows(values_only=True)):
    if i>40: break
    v=[str(c)[:25] for c in row if c not in (None,"")]
    if v: print("==",i," | ".join(v[:9]))
