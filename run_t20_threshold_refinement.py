#!/usr/bin/env python3
"""T20: avalia limiares selecionados apenas por previsões out-of-fold do treino."""
from __future__ import annotations
import argparse, csv, json, platform, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, balanced_accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from src.read_data import read_data

SEEDS=[101,202,303,404,505]
THRESHOLDS=np.round(np.arange(0.05,0.951,0.01),2)
LABELS={"linear":"Regressão Logística","knn":"KNN","svc":"SVC","random_forest":"Random Forest"}

def factories(seed:int)->dict[str,Any]:
    return {
      "linear":Pipeline([("scaler",StandardScaler()),("model",LogisticRegression(max_iter=2000,class_weight="balanced",random_state=seed))]),
      "knn":Pipeline([("scaler",StandardScaler()),("model",KNeighborsClassifier(n_neighbors=11,weights="distance"))]),
      "svc":Pipeline([("scaler",StandardScaler()),("model",SVC(kernel="rbf",C=2.0,probability=True,class_weight="balanced",random_state=seed))]),
      "random_forest":RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=seed,n_jobs=-1),
    }

def threshold_metrics(y:np.ndarray,scores:np.ndarray,t:float)->dict[str,float]:
    pred=(scores>=t).astype(int)
    return {"threshold":float(t),"balanced_accuracy":float(balanced_accuracy_score(y,pred)),"f1":float(f1_score(y,pred,zero_division=0)),"precision":float(precision_score(y,pred,zero_division=0)),"recall":float(recall_score(y,pred,zero_division=0))}

def choose_threshold(y:np.ndarray,scores:np.ndarray,metric:str)->dict[str,float]:
    candidates=[threshold_metrics(y,scores,float(t)) for t in THRESHOLDS]
    return max(candidates,key=lambda row:(row[metric],row["recall"],-abs(row["threshold"]-0.5)))

def choose_cost_threshold(y:np.ndarray,scores:np.ndarray,fn_cost:float=5.0,fp_cost:float=1.0)->dict[str,float]:
    candidates=[]
    for t in THRESHOLDS:
        metrics=threshold_metrics(y,scores,float(t))
        pred=(scores>=float(t)).astype(int)
        fn=int(np.sum((y==1)&(pred==0)))
        fp=int(np.sum((y==0)&(pred==1)))
        metrics.update({"false_negatives":fn,"false_positives":fp,"weighted_cost":float(fn_cost*fn+fp_cost*fp)})
        candidates.append(metrics)
    return min(candidates,key=lambda row:(row["weighted_cost"],-row["recall"],abs(row["threshold"]-0.5)))

def run(data_path:str,output:str,csv_path:str,figure:str)->dict[str,Any]:
    rows=[]; summary=[]
    for seed in SEEDS:
        d=read_data(data_path,test_size=0.20,random_state=seed)
        Xtr=np.asarray(d["X_train"],float); ytr=np.asarray(d["y_train"],int); Xte=np.asarray(d["X_test"],float); yte=np.asarray(d["y_test"],int)
        splitter=StratifiedKFold(n_splits=5,shuffle=True,random_state=seed)
        for name,template in factories(seed).items():
            oof=cross_val_predict(clone(template),Xtr,ytr,cv=splitter,method="predict_proba",n_jobs=1)[:,1]
            selected={"f1":choose_threshold(ytr,oof,"f1"),"balanced_accuracy":choose_threshold(ytr,oof,"balanced_accuracy"),"cost_5_to_1":choose_cost_threshold(ytr,oof,5.0,1.0)}
            final=clone(template).fit(Xtr,ytr); scores=final.predict_proba(Xte)[:,1]
            base={"seed":seed,"model_key":name,"model":LABELS[name],"threshold_policy":"fixed_0.50","threshold":0.5,**threshold_metrics(yte,scores,0.5),"roc_auc":float(roc_auc_score(yte,scores)),"average_precision":float(average_precision_score(yte,scores))}
            rows.append(base)
            for policy,choice in selected.items():
                policy_name = "train_oof_min_cost_5_to_1" if policy == "cost_5_to_1" else f"train_oof_max_{policy}"
                evaluated={"seed":seed,"model_key":name,"model":LABELS[name],"threshold_policy":policy_name,"threshold":choice["threshold"],**threshold_metrics(yte,scores,choice["threshold"]),"roc_auc":float(roc_auc_score(yte,scores)),"average_precision":float(average_precision_score(yte,scores)),"train_oof_selection":choice}
                rows.append(evaluated)
            summary.append({"seed":seed,"model_key":name,"model":LABELS[name],"train_oof_selected_thresholds":selected})
    out={"metadata":{"generated_at_utc":datetime.now(timezone.utc).isoformat(),"script":"run_t20_threshold_refinement.py","data_path":data_path,"seeds":SEEDS,"holdout_test_size":0.20,"cv_for_threshold_selection":"StratifiedKFold(n_splits=5, shuffle=True, random_state=seed) on training set only","threshold_grid":[float(x) for x in THRESHOLDS],"models":list(LABELS),"cost_policy":{"false_negative_cost":5.0,"false_positive_cost":1.0,"objective":"minimize 5*FN + 1*FP on training out-of-fold predictions"},"interpretation":"Thresholds were selected from training out-of-fold scores and evaluated on untouched holdouts. This is an internal refinement before external specialist feedback."},"rows":rows,"selection_summary":summary}
    Path(output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with Path(csv_path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["seed","model_key","model","threshold_policy","threshold","balanced_accuracy","f1","precision","recall","roc_auc","average_precision"]); w.writeheader()
        for r in rows: w.writerow({k:r.get(k) for k in w.fieldnames})
    # Aggregate holdout recall and F1 by model/policy.
    policies=["fixed_0.50","train_oof_max_f1","train_oof_max_balanced_accuracy","train_oof_min_cost_5_to_1"]
    fig,axes=plt.subplots(1,2,figsize=(14,5),constrained_layout=True)
    x=np.arange(len(LABELS)); width=0.25
    for j,metric in enumerate(["recall","f1"]):
        for k,policy in enumerate(policies):
            vals=[np.mean([r[metric] for r in rows if r["model_key"]==name and r["threshold_policy"]==policy]) for name in LABELS]
            axes[j].bar(x+(k-1)*width,vals,width,label=policy.replace("train_oof_max_","OOF max "))
        axes[j].set_xticks(x,list(LABELS.values()),rotation=35,ha="right"); axes[j].set_ylim(0,1); axes[j].set_title(metric.upper()+" no holdout"); axes[j].grid(axis="y",alpha=.25)
    axes[0].set_ylabel("média em 5 holdouts"); axes[0].legend()
    fig.suptitle("T20 — efeito de limiares escolhidos somente no treino"); fig.savefig(figure,dpi=180); plt.close(fig)
    return out

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--data",default="data/data.csv"); p.add_argument("--output",default="results/t20_threshold_refinement.json"); p.add_argument("--csv",default="results/t20_threshold_metrics.csv"); p.add_argument("--figure",default="results/t20_threshold_comparison.png"); a=p.parse_args(); out=run(a.data,a.output,a.csv,a.figure); print(f"Resultados salvos em: {a.output}"); print(f"Linhas: {len(out['rows'])}")
if __name__=="__main__": main()
