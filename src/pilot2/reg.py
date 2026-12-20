import pandas as pd, numpy as np, warnings, sys; warnings.filterwarnings('ignore')
import statsmodels.formula.api as smf
def run(X,okcol,label,quiet=False):
    X=X.copy(); X['ok']=X[okcol].astype(int); X['diff']=(X.ndiff>0).astype(int); X['same']=((X.ndiff==0)&(X.nsame>0)).astype(int); X['ld']=np.log(X.dist)
    for c in ['defn','num','gen']: X[c]=X[c].fillna('NA')
    X['hf']=X.headfirst.astype(int)
    f='ok ~ diff + same + ld + C(relb) + C(gc) + C(defn) + C(upos) + hf + C(src) + C(num) + C(gen)'
    m=smf.logit(f,X).fit(disp=0,cov_type='cluster',cov_kwds={'groups':pd.factorize(X.doc)[0]},maxiter=200)
    out={}
    for v in ['diff','same','ld']:
        b,se=m.params[v],m.bse[v]; out[v]=(np.exp(b),np.exp(b-1.96*se),np.exp(b+1.96*se),m.pvalues[v])
        if not quiet: print(f'  {label:30s} {v:5s} OR={np.exp(b):.2f}  95% CI [{np.exp(b-1.96*se):.2f}, {np.exp(b+1.96*se):.2f}]  p={m.pvalues[v]:.1e}')
    return out
if __name__=='__main__':
    Cc=pd.read_pickle('concord.pkl'); Ss=pd.read_pickle('struct.pkl')
    Cc['okb']=Cc.bert==Cc.gc; Ss['okb']=Ss.bert==Ss.gc
    print('logit(correct) ~ different-case intervener + same-case intervener + log distance + relation + gold case + definiteness + POS + direction + source + number + gender; SEs clustered by document')
    run(Cc,'okb','CAMeL-BERT concord'); run(Cc[Cc.relb=='amod'],'okb','CAMeL-BERT amod'); run(Cc[Cc.relb=='conj'],'okb','CAMeL-BERT conj'); run(Cc[Cc.gc!='g'],'okb','CAMeL-BERT concord non-gen'); run(Ss,'okb','CAMeL-BERT structural')
