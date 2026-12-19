import os,json,urllib.request,urllib.parse
K=os.environ["DATA_GO_KR_KEY"];H="https://apis.data.go.kr/1230000/ao/UsrInfoService02/"
for op in ["getPrcrmntCorpSplyPrdctInfo02","getPrcrmntCorpIndstrytyInfo02","getPrcrmntCorpBasicInfo02"]:
  for b in ["1278162483","1018159525"]:
    for dv in ["3","1"]:
      q={"serviceKey":K,"pageNo":1,"numOfRows":20,"type":"json","inqryDiv":dv,"bizno":b}
      try:
        t=urllib.request.urlopen(H+op+"?"+urllib.parse.urlencode(q,quote_via=urllib.parse.quote),timeout=30).read().decode()
      except Exception as e: t="ERR "+str(e)
      print("==",op,b,dv,t[:1500].replace("\n"," "))
