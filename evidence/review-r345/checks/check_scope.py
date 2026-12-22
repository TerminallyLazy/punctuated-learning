"""Exploratory follow-up to the current-versus-history error. One familiar edit, no scored cases."""
from argparse import ArgumentParser
from http.server import HTTPServer
from pathlib import Path
import json
import threading
from tempfile import TemporaryDirectory
import check_pair as trial

VIEWS=("current_then_earlier","earlier_then_current","requested_period_only")
PERIODS=("earlier","current")
FORMATS=("failed_check","explicit_outcome")
OPTIONS=["passed twice","failed twice","passed once and failed once"]


def query(layout,kind,period,rotation,views):
    both,current=views
    assert both.startswith(current+"\n")
    earlier,label=both[len(current)+1:].rsplit("\n",1)
    if layout=="current_then_earlier":
        data=both
    elif layout=="earlier_then_current":
        data=earlier+"\n"+current+"\n"+label
    else:
        data=current if period=="current" else earlier
    if kind=="failed_check":
        return trial.question(data,period,rotation)
    scope="earlier teaching edit" if period=="earlier" else "current restored base"
    choices=OPTIONS[rotation:]+OPTIONS[:rotation]
    letters="\n".join(k+". "+v for k,v in zip("ABC",choices,strict=True))
    return (data+"\n\nOn the "+scope+", what happened to the explicit assertion?\n"+
            letters+"\nD. That result is unavailable.",choices,OPTIONS[1 if period=="earlier" else 0])


def check(a,lab):
    assert trial.sha256(a.binary)==trial.COMPANION and trial.clean(a.host)==trial.REV
    stores,pairs,facts=trial.prepare(a.repo,a.binary,a.cache or lab/"target",lab,a.host)
    r=stores["team"]
    b=pairs["team"]
    checked,views=trial.fetch(r,a.host,b)
    packet=trial.validate(checked,trial.KEY,r.repo,a.host,model=True)
    quotes=[]
    for which,subject,outcome in [("current",facts["base"],"explicit passed"),("past",facts["edit"],"explicit failed")]:
        q,=trial.extract(trial.eligible(packet,which),"A")
        assert q["revision"]==subject[0] and outcome in q["quote"]
        quotes.append(dict(period=which,matched_revision=True,quote=q["quote"]))
    assert not trial.extract(trial.eligible(packet,"current"),"C")
    records=[]
    with HTTPServer(("127.0.0.1",0),trial.Provider) as srv:
        srv.system_prompt=trial.SYSTEM
        srv.model=trial.loadmodel(a.gguf,2)
        srv.reset_model=True
        srv.max_output=1
        srv.active=None
        t=threading.Thread(target=srv.serve_forever,daemon=True)
        t.start()
        try:
            for layout in VIEWS:
                for kind in FORMATS:
                    for period in PERIODS:
                        block=[]
                        for rotation in range(3):
                            user,options,answer=query(layout,kind,period,rotation,views)
                            answer=answer or "D"
                            tokens=trial.length(srv.model,trial.SYSTEM,user)
                            assert tokens+1<=2048 and "<|" not in user
                            assert trial.fetch(r,a.host,b)==(checked,views)
                            result=trial.ask(a.host/"a0lite/__main__.py",srv,user)
                            assert trial.fetch(r,a.host,b)==(checked,views)
                            assert result["prompt"]==tokens and result["generated"]<=1
                            letter=result["response"].strip()
                            picked=(options+["D"])["ABCD".index(letter)] if letter in ("A","B","C","D") and result["generated"]==1 else "invalid"
                            block.append(dict(rotation=rotation,selected=picked,expected=answer,
                                              correct=picked==answer,input_tokens=tokens))
                        n=sum(row["correct"] for row in block)
                        records.append(dict(layout=layout,kind=kind,period=period,correct=n,rows=block))
                        print(layout,kind,period,n,"/3",file=trial.sys.stderr,flush=True)
        finally:
            srv.shutdown()
            t.join()
    assert trial.clean(a.repo)==trial.BASE and trial.clean(a.host)==trial.REV
    return dict(scope="exploratory after initial error, one new replay of same known edit",
                host=trial.REV,model=trial.MODEL,companion=trial.COMPANION,base=facts["base"],
                edit=facts["edit"],probe=facts["probe"],shared_facts=facts["same_exposed_facts"],
                direct_quotes=quotes,quoted_cause=None,direct_calls=0,diagnostics=records,
                diagnostic_calls=36,scored_proposals=0)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for field in ("repo","host","gguf","binary","cache"):
        p.add_argument("--"+field,required=field!="cache",type=Path)
    args=p.parse_args()
    for field in ("repo","host","gguf","binary"):
        setattr(args,field,getattr(args,field).resolve(strict=True))
    if args.cache:
        args.cache=args.cache.resolve()
        assert not args.cache.is_relative_to(args.repo) and not args.cache.is_relative_to(args.host)
    with TemporaryDirectory() as temp:
        print(json.dumps(check(args,Path(temp)),indent=2))
