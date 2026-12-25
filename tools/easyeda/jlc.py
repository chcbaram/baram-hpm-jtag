import json,sys,urllib.request,time
def q(kw,n=5,lib=None):
    b={"keyword":kw,"currentPage":1,"pageSize":n,"searchSource":"search"}
    if lib: b["componentLibraryType"]=lib
    r=urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(r,timeout=30))
    return (d.get("data",{}).get("componentPageInfo",{}) or {}).get("list") or []
def row(c): return [c.get("componentCode"),c.get("componentModelEn"),c.get("componentSpecificationEn"),"BASIC" if c.get("componentLibraryType")=="base" else ("PREF" if c.get("preferredComponentFlag") else "EXT"),c.get("stockCount"),(c.get("componentPrices") or [{}])[0].get("productPrice"),(c.get("describe") or "")[:80]]
if __name__=="__main__":
    for k in sys.argv[1:]:
        lib=None
        if k.startswith("base:"): k=k[5:]; lib="base"
        try:
            L=q(k,6 if lib or not k.startswith("C") else 3,lib)
            if k[1:].isdigit(): L=[c for c in L if c["componentCode"]==k] or [{"componentCode":k+" NOTFOUND"}]
            for c in L: print(k,"|",*row(c),sep="  ")
        except Exception as e: print(k,"ERR",e)
        time.sleep(.25)
