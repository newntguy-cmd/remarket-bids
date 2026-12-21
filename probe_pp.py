import os,json,urllib.request,urllib.parse
K=urllib.parse.unquote(os.environ["DATA_GO_KR_KEY"].strip());H="https://apis.data.go.kr/1230000"
def g(path,q):
  q=dict(q,serviceKey=K,type="json",pageNo=1,numOfRows=q.get("numOfRows",3))
  try: t=urllib.request.urlopen(H+path+"?"+urllib.parse.urlencode(q,quote_via=urllib.parse.quote),timeout=40).read().decode()
  except Exception as e: t="ERR "+str(e)
  print("==",path,t[:1800].replace("\n"," "))
n="R26BK01839288"
g("/as/ScsbidInfoService/getOpengResultListInfoCnstwkPreparPcDetail",{"inqryDiv":"2","bidNtceNo":n})
g("/as/ScsbidInfoService/getOpengResultListInfoCnstwkPreparPcDetail",{"inqryDiv":"1","inqryBgnDt":"202612180000","inqryEndDt":"202612182359"})
g("/ad/BidPublicInfoService/getBidPblancListInfoCnstwkBsisAmount",{"inqryDiv":"2","bidNtceNo":n})
g("/ad/BidPublicInfoService/getBidPblancListInfoCnstwkBsisAmount",{"inqryDiv":"1","inqryBgnDt":"202612180000","inqryEndDt":"202612182359"})
g("/as/ScsbidInfoService/getOpengResultListInfoCnstwk",{"inqryDiv":"2","bidNtceNo":n})
